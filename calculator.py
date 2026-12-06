"""Deterministic calculator plus a deliberately bounded, inspectable router."""
from __future__ import annotations
import ast
import operator as op
import re
from dataclasses import dataclass, asdict

_ALLOWED_BINOPS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.Pow: op.pow,
    ast.Mod: op.mod,
}
_ALLOWED_UNARY = {ast.UAdd: op.pos, ast.USub: op.neg}


@dataclass
class Calculation:
    expression: str
    result: float | None
    route: str
    error: str | None = None
    # Only set by the `amortization` route: one entry per loan scenario (see amortize()).
    scenarios: list[dict] | None = None

    def to_dict(self):
        d = asdict(self)
        if d.get("scenarios"):  # keep logs readable: summarise the balance path
            for sc in d["scenarios"]:
                b = sc.pop("balances")
                sc["balance_points"] = len(b)
                sc["final_balance"] = b[-1]
        return d


def safe_eval(expression: str) -> float:
    """Evaluate arithmetic containing numbers, parentheses, + - * / ** and %."""
    tree = ast.parse(expression, mode="eval")

    def visit(node):
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_BINOPS:
            return _ALLOWED_BINOPS[type(node.op)](visit(node.left), visit(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_UNARY:
            return _ALLOWED_UNARY[type(node.op)](visit(node.operand))
        raise ValueError("Only basic arithmetic expressions are allowed.")

    result = visit(tree)
    if abs(result) > 1e15:
        raise ValueError("Result is outside the permitted range.")
    return float(result)


def _number(s: str) -> float:
    return float(s.replace(",", ""))


def amortize(principal: float, annual_rate_pct: float, months: int) -> dict:
    """Fixed-rate, monthly-compounding, level-payment amortization. No fees.

    Returns the payment, totals and the month-by-month remaining balance (index 0 is the
    starting balance), which is what the repayment-plan visual plots.
    """
    if principal <= 0 or months <= 0 or annual_rate_pct < 0:
        raise ValueError("Principal and term must be positive and the rate non-negative.")
    r = annual_rate_pct / 100 / 12
    payment = principal / months if r == 0 else principal * r / (1 - (1 + r) ** -months)
    balances = [principal]
    balance = principal
    for _ in range(months):
        balance = balance * (1 + r) - payment
        balances.append(max(balance, 0.0))
    total_paid = payment * months
    return {
        "principal": principal,
        "annual_rate_pct": annual_rate_pct,
        "months": months,
        "monthly_payment": payment,
        "total_paid": total_paid,
        "total_interest": total_paid - principal,
        "balances": balances,
    }


# Amortization routing is deliberately narrow: one dollar balance, one or more percentage
# rates, one term, and a loan/payment word. Anything else falls through to the older routes.
_AMOUNT_RE = re.compile(r"\$\s?(?P<amt>\d[\d,]*(?:\.\d+)?)\s*(?P<k>[kK]\b)?")
_RATE_RE = re.compile(r"(?P<rate>\d+(?:\.\d+)?)\s*%")
_TERM_RE = re.compile(r"(?P<n>\d+)\s*-?\s*(?P<unit>years?|yrs?|months?)\b(?!\s*old)", re.IGNORECASE)
_MAX_SCENARIOS = 4
_LOAN_WORD_RE = re.compile(r"\b(loans?|owe|balance|borrow\w*|debt|refinanc\w*|payments?)\b", re.IGNORECASE)


def _route_amortization(query: str) -> Calculation | None:
    if not _LOAN_WORD_RE.search(query):
        return None
    amount = _AMOUNT_RE.search(query)
    rates = list(dict.fromkeys(float(m.group("rate")) for m in _RATE_RE.finditer(query)))
    terms = list(dict.fromkeys(
        int(m.group("n")) * (12 if m.group("unit").lower().startswith("y") else 1)
        for m in _TERM_RE.finditer(query)
    ))
    if not (amount and rates and terms):
        return None
    principal = _number(amount.group("amt")) * (1000 if amount.group("k") else 1)
    # Several rates (refinance offer) and/or several terms (10 vs 20 years) -> scenarios.
    pairs = [(x, n) for n in terms for x in rates][:_MAX_SCENARIOS]
    expr = "; ".join(
        f"{principal:g}*({x:g}/100/12)/(1-(1+{x:g}/100/12)**-{n})" for x, n in pairs
    )
    try:
        scenarios = [amortize(principal, x, n) for x, n in pairs]
    except Exception as e:
        return Calculation(expr, None, "amortization", str(e))
    return Calculation(expr, scenarios[0]["monthly_payment"], "amortization", scenarios=scenarios)


def route_calculation(query: str) -> Calculation | None:
    """Route only a few transparent calculation forms.

    Supported automatically:
      * explicit `CALC: expression`
      * loan amortization: `$BALANCE ... R% ... N years/months` (+ a loan word); several
        rates become several scenarios (e.g. current loan vs. refinance offer)
      * `X% of Y`
      * `$X per month for Y months/years`

    This is intentionally not a general natural-language math agent. Students can inspect
    and modify these routing rules as a bounded intervention.
    """
    explicit = re.search(r"CALC:\s*(.+)$", query, flags=re.IGNORECASE)
    if explicit:
        expr = explicit.group(1).strip()
        try:
            return Calculation(expr, safe_eval(expr), "explicit_CALC")
        except Exception as e:
            return Calculation(expr, None, "explicit_CALC", str(e))

    amort = _route_amortization(query)
    if amort:
        return amort

    pct = re.search(
        r"(?P<pct>\d+(?:\.\d+)?)\s*%\s+of\s+\$?(?P<amt>\d[\d,]*(?:\.\d+)?)",
        query,
        flags=re.IGNORECASE,
    )
    if pct:
        expr = f"{_number(pct.group('pct'))}/100*{_number(pct.group('amt'))}"
        try:
            return Calculation(expr, safe_eval(expr), "percent_of")
        except Exception as e:
            return Calculation(expr, None, "percent_of", str(e))

    periodic = re.search(
        r"\$?(?P<amt>\d[\d,]*(?:\.\d+)?)\s*(?:/|per\s+|a\s+)month\b[^.?!]{0,40}?\s(?:for|over)\s+(?P<n>\d+(?:\.\d+)?)\s*(?P<unit>months?|years?)",
        query,
        flags=re.IGNORECASE,
    )
    if periodic:
        amount = _number(periodic.group("amt"))
        n = _number(periodic.group("n"))
        multiplier = 12 if periodic.group("unit").lower().startswith("year") else 1
        expr = f"{amount}*{n}*{multiplier}"
        try:
            return Calculation(expr, safe_eval(expr), "periodic_total")
        except Exception as e:
            return Calculation(expr, None, "periodic_total", str(e))

    return None


def format_calculator_block(calc: Calculation | None) -> str:
    if calc is None:
        return ""
    if calc.error:
        return (
            "DETERMINISTIC CALCULATOR ERROR\n"
            f"Route: {calc.route}\nExpression: {calc.expression}\nError: {calc.error}"
        )
    if calc.scenarios:
        lines = [
            "DETERMINISTIC CALCULATOR",
            f"Route: {calc.route}",
            "Assumptions: fixed rate, monthly compounding, level monthly payments, no fees.",
        ]
        for i, sc in enumerate(calc.scenarios, 1):
            lines.append(
                f"Scenario {i}: ${sc['principal']:,.2f} at {sc['annual_rate_pct']:g}% for "
                f"{sc['months']} months -> monthly payment ${sc['monthly_payment']:,.2f}; "
                f"total paid ${sc['total_paid']:,.2f}; total interest ${sc['total_interest']:,.2f}"
            )
        if len(calc.scenarios) > 1:
            base = calc.scenarios[0]
            for i, sc in enumerate(calc.scenarios[1:], 2):
                lines.append(
                    f"Scenario 1 minus scenario {i}: total-paid difference "
                    f"${base['total_paid'] - sc['total_paid']:,.2f}"
                )
        lines.append(
            "A repayment-plan chart (remaining balance by month for each scenario) and a "
            "summary table are displayed to the user next to this answer."
        )
        return "\n".join(lines)
    return (
        "DETERMINISTIC CALCULATOR\n"
        f"Route: {calc.route}\nExpression: {calc.expression}\nResult: {calc.result:g}"
    )
