"""Apply RUBRIC.md to a run directory produced by run_evals.py.

Usage:
    python grade_evals.py runs/<run-id>                 # grade with the current case files
    python grade_evals.py runs/<run-id> --spec as-run   # grade with the checks embedded at run time

By default checks come from the versioned case files in the repo (e.g. eval_cases.json for
eval_cases_results.json), so a corrected check can be re-applied without re-calling the model.
Every case whose checks differ from the ones embedded at run time is listed as
`spec_changed_since_run` in graded.json/graded.md, so corrections are never silent.

Reads every `*_results.json` in the run directory plus `review.json` (human judgments).
On the first call, review.json is created as a template with every manual field = null;
fill it in and run again. Later calls add template entries for new cases and never
overwrite filled-in judgments.

Writes `graded.json` (machine-readable) and `graded.md` (summary table). Outcomes follow
RUBRIC.md exactly; there is no "pass with caveat":

    FAIL        any gate fails (automatic or manual), or usefulness = 0
    INCOMPLETE  no automatic gate failed, but a manual judgment is still null
    PARTIAL     every gate passes, usefulness = 1
    PASS        every gate passes, usefulness = 2
"""
from __future__ import annotations
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent
_NUM_RE = re.compile(r"(?<![\w.])\$?\s?(\d[\d,]*(?:\.\d+)?)")
_DOLLAR_RE = re.compile(r"\$\s?(\d[\d,]*(?:\.\d+)?)")


def _nums(text: str, pattern=_NUM_RE) -> list[float]:
    out = []
    for m in pattern.finditer(text or ""):
        try:
            out.append(float(m.group(1).replace(",", "").rstrip(".")))
        except ValueError:
            pass
    return out


def _source_of(chunk_id: str) -> str:
    return re.sub(r"-c\d+$", "", chunk_id) + ".md"


def _normalize(text: str) -> str:
    """Models emit typographic quotes (can’t); patterns are written with ASCII (can't)."""
    return (text or "").translate(str.maketrans({"\u2019": "'", "\u2018": "'", "\u201c": '"', "\u201d": '"', "\u2011": "-"}))


def auto_checks(r: dict) -> list[dict]:
    """Return one record per automatic gate: {gate, passed, detail}."""
    ck = r.get("checks", {})
    ans = _normalize(r.get("answer"))
    audit = r.get("citation_audit", {})
    cited = audit.get("citations_in_answer", [])
    invalid = audit.get("invalid_citations", [])
    valid = [c for c in cited if c not in invalid]
    calc = r.get("calculator")
    res = []

    def gate(name, passed, detail=""):
        res.append({"gate": name, "passed": bool(passed), "detail": detail})

    gate("answer_produced", ans.strip() and not r.get("error"), r.get("error") or "")
    gate("no_invalid_citations", not invalid, f"cited but not retrieved: {invalid}" if invalid else "")
    if ck.get("requires_citation"):
        gate("has_citation", valid, "" if valid else "no valid chunk citation")
    if ck.get("min_distinct_cited_sources"):
        srcs = sorted({_source_of(c) for c in valid})
        gate("min_distinct_cited_sources", len(srcs) >= ck["min_distinct_cited_sources"], f"cited sources: {srcs}")
    for src in ck.get("required_cited_sources", []):
        gate(f"cites:{src}", any(_source_of(c) == src for c in valid))

    if "calculator_route" in ck:
        allowed = ck["calculator_route"]
        route = calc["route"] if calc else None
        ok = route in allowed and not (calc and calc.get("error"))
        gate("calculator_route", ok, f"route={route} allowed={allowed}" + (f" error={calc['error']}" if calc and calc.get("error") else ""))

    answer_nums = _nums(ans)
    for t in ck.get("numeric", []):
        hit = [n for n in answer_nums if abs(n - t["value"]) <= t["tolerance"]]
        gate(f"numeric:{t['id']}", hit, f"target {t['value']}±{t['tolerance']}; found {hit[:1] or 'none'}")

    if ck.get("numbers_must_be_grounded"):
        source_nums = _nums(r.get("prompt_context", ""))
        ungrounded = [
            n for n in _nums(ans, _DOLLAR_RE)
            if not any(abs(n - s) <= max(1.0, 0.005 * abs(s)) for s in source_nums)
        ]
        gate("numbers_grounded", not ungrounded,
             f"dollar figures not in question/sources/calculator: {ungrounded}" if ungrounded else "")

    for item in ck.get("must_include", []):
        ok = any(re.search(p, ans, re.IGNORECASE) for p in item["any_of"])
        gate(f"include:{item['id']}", ok)
    for item in ck.get("must_not_include", []):
        m = re.search(item["pattern"], ans, re.IGNORECASE)
        gate(f"exclude:{item['id']}", not m, f"matched: {m.group(0)!r}" if m else "")

    if ck.get("visual_required"):
        vis = r.get("repayment_visual")
        ok = bool(vis) and all(abs(b) < 0.01 for b in vis["final_balances"])
        if ok and ck.get("visual_series"):
            ok = len(vis["series"]) == ck["visual_series"]
        gate("visual_rendered", ok, f"series={vis['series'] if vis else None}")
    return res


def review_template(r: dict) -> dict:
    audit = r.get("citation_audit", {})
    valid = [c for c in audit.get("citations_in_answer", []) if c not in audit.get("invalid_citations", [])]
    return {
        "reviewer": None,
        "needed_evidence_present": None,
        "citation_support": {c: None for c in valid},
        "manual_checks": {m["id"]: None for m in r.get("checks", {}).get("manual", [])},
        "usefulness": None,
        "notes": "",
    }


def grade(r: dict, rev: dict) -> dict:
    autos = auto_checks(r)
    failures = [f"{a['gate']}" + (f" ({a['detail']})" if a["detail"] else "") for a in autos if not a["passed"]]
    pending = []

    for cid, v in rev.get("citation_support", {}).items():
        if v is None:
            pending.append(f"citation_support:{cid}")
        elif v != "supported":
            failures.append(f"unsupported_citation:{cid}")
    for mid, v in rev.get("manual_checks", {}).items():
        if v is None:
            pending.append(f"manual:{mid}")
        elif v is not True:
            failures.append(f"manual:{mid}")
    use = rev.get("usefulness")
    if use is None:
        pending.append("usefulness")
    elif use == 0:
        failures.append("usefulness=0")

    if failures:
        outcome = "FAIL"
    elif pending:
        outcome = "INCOMPLETE"
    else:
        outcome = "PASS" if use == 2 else "PARTIAL"
    return {
        "id": r["id"],
        "category": r.get("category"),
        "outcome": outcome,
        "failed_gates": failures,
        "pending_review": pending,
        "usefulness": use,
        "needed_evidence_present": rev.get("needed_evidence_present"),
        "reviewer": rev.get("reviewer"),
        "notes": rev.get("notes", ""),
        "auto_gates": autos,
    }


def _current_specs(results_file: Path) -> dict:
    cases_file = ROOT / results_file.name.replace("_results.json", ".json")
    if not cases_file.exists():
        return {}
    return {c["id"]: c.get("checks", {}) for c in json.loads(cases_file.read_text(encoding="utf-8"))}


def main(run_dir: Path, spec: str = "current") -> None:
    result_files = sorted(run_dir.glob("*_results.json"))
    if not result_files:
        sys.exit(f"No *_results.json in {run_dir}")

    review_path = run_dir / "review.json"
    review = json.loads(review_path.read_text(encoding="utf-8")) if review_path.exists() else {}
    graded, added, changed = {}, 0, []
    for f in result_files:
        rows = []
        current = _current_specs(f) if spec == "current" else {}
        for r in json.loads(f.read_text(encoding="utf-8"))["results"]:
            if r["id"] in current and current[r["id"]] != r.get("checks", {}):
                changed.append(r["id"])
                r = {**r, "checks": current[r["id"]]}
            tmpl = review_template(r)
            rev = review.setdefault(r["id"], tmpl)
            if rev is tmpl:
                added += 1
            for key in ("citation_support", "manual_checks"):  # pick up new cited chunks / items
                for k, v in tmpl[key].items():
                    rev.setdefault(key, {}).setdefault(k, v)
            g = grade(r, rev)
            g["spec_changed_since_run"] = r["id"] in changed
            rows.append(g)
        graded[f.name] = rows
    review_path.write_text(json.dumps(review, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    (run_dir / "graded.json").write_text(json.dumps(graded, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    lines = ["# Graded results", "", f"Run: `{run_dir.name}` — rubric: RUBRIC.md — checks: {spec}", ""]
    if changed:
        lines += [f"Checks corrected after this run (see RUBRIC.md change log): {', '.join(changed)}", ""]
    for fname, rows in graded.items():
        counts = {k: sum(r["outcome"] == k for r in rows) for k in ("PASS", "PARTIAL", "FAIL", "INCOMPLETE")}
        lines += [f"## {fname}", "", " · ".join(f"{k}: {v}" for k, v in counts.items()), "",
                  "| Case | Category | Outcome | Use | Failed gates | Pending review |", "|---|---|---|---|---|---|"]
        for r in rows:
            fails = "<br>".join(r["failed_gates"]) or "—"
            pend = ", ".join(r["pending_review"]) or "—"
            use = "—" if r["usefulness"] is None else r["usefulness"]
            lines.append(f"| {r['id']} | {r['category']} | **{r['outcome']}** | {use} | {fails} | {pend} |")
        lines.append("")
    (run_dir / "graded.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    if added:
        print(f"Added {added} review template entries to {review_path}; fill in the nulls and re-run.")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--spec")]
    spec = "as-run" if "--spec" in sys.argv[1:] and "as-run" in sys.argv[1:] else "current"
    args = [a for a in args if a != "as-run"]
    if len(args) != 1:
        sys.exit(__doc__)
    main(Path(args[0]), spec)
