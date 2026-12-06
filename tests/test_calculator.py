"""Deterministic calculator: plain-language routing (no CALC: expression supplied)."""
import pytest

from calculator import amortize, format_calculator_block, route_calculation


def test_amortization_matches_closed_form_d2():
    sc = amortize(45000, 6.8, 120)
    assert sc["monthly_payment"] == pytest.approx(517.86, abs=0.01)
    assert sc["total_interest"] == pytest.approx(17143.38, abs=0.01)
    assert sc["balances"][0] == 45000
    assert sc["balances"][-1] == pytest.approx(0, abs=0.01)
    assert len(sc["balances"]) == 121


def test_zero_rate():
    sc = amortize(12000, 0, 24)
    assert sc["monthly_payment"] == 500
    assert sc["total_interest"] == 0


def test_routes_natural_language_question_without_calc():
    q = ("I owe $45,000 at 6.8% fixed on a 10-year standard plan. "
         "What is my monthly payment and how much total interest will I pay?")
    calc = route_calculation(q)
    assert calc.route == "amortization" and calc.error is None
    assert calc.result == pytest.approx(517.86, abs=0.01)
    assert "$17,143.38" in format_calculator_block(calc)


def test_refinance_comparison_two_scenarios_h1():
    q = ("I have $60,000 in Direct Loans at 6.0% with 10 years left. A lender offers me "
         "4.5% fixed for 10 years to refinance. How much would I save over the full term?")
    calc = route_calculation(q)
    assert [s["annual_rate_pct"] for s in calc.scenarios] == [6.0, 4.5]
    a, b = calc.scenarios
    assert a["monthly_payment"] == pytest.approx(666.12, abs=0.01)
    assert b["monthly_payment"] == pytest.approx(621.83, abs=0.01)
    assert a["total_paid"] - b["total_paid"] == pytest.approx(5315.11, abs=0.01)
    assert "$5,315.11" in format_calculator_block(calc)


def test_explicit_calc_still_wins():
    calc = route_calculation("I owe $45,000 at 6.8% for 10 years. CALC: 2+2")
    assert calc.route == "explicit_CALC" and calc.result == 4


@pytest.mark.parametrize("q,route", [
    ("What is 8% of $5,000?", "percent_of"),
    ("I pay $380 per month for 10 years. What is the total?", "periodic_total"),
    # N3 phrasing: words between "per month" and "for" (failed before the fix)
    ("If I keep paying $380 per month on my student loan for 10 years, how much total?", "periodic_total"),
    ("Can I get my loans forgiven?", None),
    # Income-based payment: the router has no rule, so the model must not estimate it.
    ("My income is $52,000 and my family size is 3. What will my RAP payment be?", None),
])
def test_other_routes_unchanged(q, route):
    calc = route_calculation(q)
    assert (calc.route if calc else None) == route


def test_to_dict_summarises_balance_path():
    d = route_calculation("I owe $10,000 at 5% over 5 years. What is my payment?").to_dict()
    sc = d["scenarios"][0]
    assert "balances" not in sc and sc["balance_points"] == 61
    assert sc["final_balance"] == pytest.approx(0, abs=0.01)


def test_term_comparison_builds_two_scenarios():
    calc = route_calculation("My balance is $40,000 at 6.5%. Compare repaying it over 10 years versus 20 years.")
    assert [s["months"] for s in calc.scenarios] == [120, 240]
    assert calc.scenarios[1]["total_interest"] > calc.scenarios[0]["total_interest"]


def test_age_is_not_a_loan_term():
    calc = route_calculation("I am 41 years old and owe $95,000 at 7%. What happens if I pay for 20 years?")
    assert [s["months"] for s in calc.scenarios] == [240]
