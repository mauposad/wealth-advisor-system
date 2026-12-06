# Changelog

## v0.4 — 2026-12-05 (response to evaluation feedback)

- **Rubric applied mechanically**: `grade_evals.py` + `RUBRIC.md`. Invalid/unsupported citations and
  missing required behaviors are FAIL; unreviewed cases are INCOMPLETE, never a pass.
- **Usefulness criterion** (0–2, anchored) added to the rubric.
- Every case now has a machine-checkable `checks` block next to its prose `expected_behavior`.
- **Numerical cases without `CALC:`** (`numerical_cases.json`, N1–N5) and a plain-language
  amortization route in `calculator.py` (multiple rates/terms → scenarios).
- Periodic-total route now tolerates words between "per month" and "for" (found by N3).
- **Repayment-plan visual** in the app (balance-by-month chart + summary table), with unit and
  Streamlit AppTest coverage, and visual eval cases (V1–V2). Fixed a NaN tail in term comparisons
  found by V2.
- `run_evals.py` takes several case files and `--out-dir`; records the rendered visual.
- **Raw run outputs committed** under `runs/` (two runs, gpt-5.6-luna via CMU AI Gateway).
- `SOURCE_VERIFICATION.md`: method and claim ledger for checking corpus summaries;
  `tests/test_sources.py` enforces provenance.
- README rewritten for this system with a reviewer verification path.

## v0.3 — 2026-08-31

- unified the live app and evaluation runner on one shared system prompt (`prompts.py`)
- moved persistent scope/suitability/escalation policy out of the retrieval corpus
- added short conversation history to the live model context
- added transparent bounded calculator routing beyond explicit `CALC:`
- made the smoke test corpus-independent
- added citation auditing and full retrieval/prompt evidence to `run_evals.py`
- added reproducibility manifests with model/backend, top-k, prompt hash and corpus fingerprint
- added a Streamlit **Reload corpus** control
- revised the TA guide around retrieval-first diagnosis and a bounded source intervention
- added `recitation_materials/07_cash_flow_priority.md`

## v0.2

- fixed empty OpenAI base-URL handling
- added TA recitation guide and OpenAI connectivity test
