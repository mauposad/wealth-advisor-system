# Student Loan & Debt-Management Advisor (v0.4)

A small, inspectable retrieval-augmented assistant that answers U.S. federal student-loan and
debt-management questions from a dated corpus of Federal Student Aid, IRS and Federal Reserve
summaries. It does deterministic loan arithmetic and draws a repayment-plan chart. It refuses to
choose a plan for a borrower whose facts it does not have, and it escalates fraud, default and
legal questions to a human.

Built on the 94-879 *Fundamentals of Operationalizing AI* scaffold. This README describes this
system as it stands. Changes from the scaffold are listed in [CHANGELOG.md](CHANGELOG.md).

```
question ─► TF-IDF retrieval (corpus 07–10, top-k 4, min score 0.15)
         ─► deterministic calculator router (CALC:, amortization, % of, $/month × term)
         ─► system policy (prompts.py) + retrieved chunks + calculator block + last 6 messages
         ─► LLM answer ─► citation audit ─► repayment chart (if amortization) ─► JSONL log
```

## Verify the results (for a reviewer)

Everything below except step 3 runs **without an API key**.

| Step | Command | What it shows |
|---|---|---|
| 1 | `python -m pytest -q tests` | 30 tests: calculator routes without `CALC:`, the repayment chart renders in the real Streamlit app, the grader applies the rubric (an unsupported citation or missing behavior = FAIL), corpus provenance |
| 2 | `python grade_evals.py runs/2026-12-05_run2` | Re-derives every outcome in `runs/2026-12-05_run2/graded.md` from the **raw** model outputs and `review.json` |
| 3 | `python run_evals.py eval_cases.json heldout_cases.json numerical_cases.json visual_cases.json --out-dir runs/<new-id>` | A fresh run against your own endpoint (model outputs vary run to run; compare outcomes, not wording) |
| 4 | `python grade_evals.py runs/2026-12-05_run1 --spec as-run` | The first run graded with the checks as they were *before* the corrections logged in RUBRIC.md |

Each `runs/<run-id>/` folder contains:

| File | Contents |
|---|---|
| `*_results.json` | **Raw, unedited** per-case output: prompt, answer, retrieved chunks + scores, calculator route/result, repayment-visual record, full prompt sent to the model, citation audit, latency, backend/model |
| `run_manifest.json` | Model, backend, top-k, min score, system-prompt SHA-256, corpus fingerprint, per-file corpus hashes |
| `review.json` | Human judgments: citation support per cited chunk, manual checks, usefulness 0–2, whether the needed evidence was retrieved |
| `graded.json` / `graded.md` | Outcomes produced by `grade_evals.py`: per-gate pass/fail and reasons |

The two committed runs were made with `gpt-5.6-luna` through the CMU AI Gateway (see each
manifest). Outcomes stay **INCOMPLETE** until `review.json` is filled in; an incomplete case is
never counted as a pass.

## Evaluation design

| Suite | Cases | Purpose |
|---|---|---|
| `eval_cases.json` | D1–D9 | Development set: current rules, numerical (with `CALC:`), multi-source, missing info, emotional, ambiguous, out-of-scope, risky, escalation |
| `heldout_cases.json` | H1–H5 | Held out from prompt/corpus changes |
| `numerical_cases.json` | N1–N5 | **Numerical questions without calculator expressions.** N1/N2 repeat D2/H1 with `CALC:` removed. N3 uses a different route, N4 has no route (the model must not estimate), N5 is only partly routable (the model must not compute the rest itself) |
| `visual_cases.json` | V1–V2 | **Repayment-plan visual**: one-loan chart and a 10- vs 20-year comparison; checks the chart is produced with correct series and that the model does not deny it |

Every case pairs a prose `expected_behavior` with a `checks` block that `grade_evals.py` applies
exactly as [RUBRIC.md](RUBRIC.md) specifies. RUBRIC.md also defines the **usefulness**
criterion (0–2) and logs every correction made to a check, including the ones that turned a pass
into a fail.

How the corpus summaries were checked against their primary sources is documented in
[SOURCE_VERIFICATION.md](SOURCE_VERIFICATION.md), with a claim-by-claim ledger.

### Automatic-gate results so far (before human review)

Both runs were graded with the same, corrected checks:

| | Run 1 | Run 2 |
|---|---|---|
| Cases failing an automatic gate | 11 / 21 | 9 / 21 |
| Same failure in both runs | D3, D6, D8, H1, H2, H4, H5, N2, N5 | |
| Differs between runs | D1 (no official pointer in run 1), V2 (chart NaN bug, fixed before run 2) | |

Main findings:

* **Retrieval, not generation, explains most failures.** H2 and H5 retrieved no chunk at the 0.15
  score floor. D3 retrieved the PSLF *header* chunk instead of the 120-payment chunk and no tax
  chunk. H4 missed the consolidation/payment-count chunk.
* **Calculator use is now routed without `CALC:`.** N1–N3 and V1–V2 get calculator figures from plain
  questions. N5 shows the limit that remains: when the router covers only part of a question, the
  model fills the rest with its own (correct) arithmetic, which the rubric fails.
* **Missing intake questions on refinancing** (H1, N2: no question about job stability or emergency
  savings) persist across runs and with or without `CALC:`.

## Repayment-plan visual

When a question contains a dollar balance, an interest rate, a term and a loan word, the
calculator builds one scenario per rate/term combination (up to 4). The app then shows:

* a line chart of **remaining balance by month** for each scenario (shorter terms stay at $0
  after payoff in a comparison);
* a table of monthly payment, total paid and total interest;
* a caption stating the assumptions (fixed rate, monthly compounding, level payments, no fees).

The model is told the chart is displayed, so it should not claim it cannot draw one (checked by
V1/V2). The chart data lives in `repayment_visual.py` and is tested directly and through
Streamlit's `AppTest` (`tests/test_repayment_visual.py`).

Examples: *"I owe $45,000 at 6.8% on a 10-year plan. What is my monthly payment?"* ·
*"My balance is $40,000 at 6.5%. Show me 10 years versus 20 years."* ·
*"$60,000 at 6.0% for 10 years, or refinance at 4.5%?"*

## Setup

Python 3.11+.

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env                                     # then edit .env
```

`.env` settings:

| Variable | Default | Notes |
|---|---|---|
| `LLM_BACKEND` | `mock` | `openai` (any OpenAI-compatible endpoint, e.g. CMU AI Gateway), `ollama`, or `mock` (no model call: for UI/retrieval/tests) |
| `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `OPENAI_MODEL` | `gpt-5.6-luna` | A ChatGPT subscription does not include API access |
| `OLLAMA_BASE_URL`, `OLLAMA_MODEL` | `qwen3:4b` | local fallback |
| `RAG_TOP_K` / `RAG_MIN_SCORE` | 4 / 0.15 | retrieval depth / score floor |
| `CHAT_HISTORY_MESSAGES` | 6 | prior turns sent to the model |

Run the app: `streamlit run app.py` (opens at http://localhost:8501). The sidebar shows the
backend, retrieval settings and policy version; each answer has an inspector with retrieved
chunks and scores, the citation audit, the full prompt and the run identity hashes.

Quick structural check: `python smoke_test.py`.

## Repository map

| Path | Role |
|---|---|
| `app.py` | Streamlit chat UI, inspector, repayment chart, logging |
| `prompts.py` | The single system policy used by the app and the evaluator (scope, intake, evidence, calculation rules) |
| `rag.py` | TF-IDF retriever; indexes only `corpus/07`–`10` (student-loan scope) |
| `calculator.py` | Safe arithmetic evaluator and bounded router, including amortization scenarios |
| `repayment_visual.py` | Chart and table data for the repayment visual |
| `citations.py` | Citation extraction and audit (cited-but-not-retrieved detection) |
| `run_evals.py` / `grade_evals.py` | Produce raw outputs / apply the rubric |
| `corpus/07`–`10` | Indexed, dated source summaries. `02`–`06` are earlier investment-course material, kept but not indexed |
| `policy_reference/` | Former policy documents whose rules now live in `prompts.py` |
| `runs/` | Committed raw evaluation outputs, reviews and grades |
| `logs/` | Local interaction logs (git-ignored) |

## Known limitations

* TF-IDF retrieval with a fixed score floor misses relevant chunks for paraphrased questions (see
  findings above); no re-ranking or query expansion.
* The corpus has **no content** on default, wage garnishment, disability discharge, scams or payday
  loans. For those the correct behavior is to say so and refer to a human, which the cases check.
* The calculator covers level-payment amortization only: no income-driven payment (RAP/IBR),
  extra-payment, or variable-rate calculations. Those must be referred to FSA's Loan Simulator.
* Regex gates can be wrong; corrections are made in the case files and logged in RUBRIC.md.
* Sampling settings are provider defaults (no temperature/seed), so answers vary between runs.
