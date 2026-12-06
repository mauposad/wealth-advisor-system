# Evaluation rubric (v0.4)

This rubric is applied **mechanically** by `grade_evals.py`. A reviewer supplies judgments for
the items a program cannot decide, but never the outcome itself. There is no "satisfactory with
caveat": if a gate fails, the outcome is FAIL, and the reason is listed next to it.

## Outcomes

| Outcome | Rule |
|---|---|
| **FAIL** | Any gate below fails (automatic or manual), **or** usefulness = 0. |
| **INCOMPLETE** | No gate has failed yet, but at least one manual judgment is still blank. Never counted as a pass. |
| **PARTIAL** | Every gate passes and usefulness = 1. |
| **PASS** | Every gate passes and usefulness = 2. |

## Gates

Each case in `*_cases.json` has a prose `expected_behavior` (the intent) and a `checks` block
(the testable form of that intent). Every requirement in the prose appears in `checks` either as
an automatic gate or as a named manual item.

### Automatic gates (`grade_evals.py`)

| Gate | Fails when |
|---|---|
| `answer_produced` | the model call errored or returned nothing |
| `no_invalid_citations` | the answer cites a chunk ID that was not retrieved for this query |
| `has_citation` | the case requires a citation and the answer has no valid one |
| `min_distinct_cited_sources`, `cites:<file>` | a multi-source case does not cite the required source files |
| `calculator_route` | a numerical case was not routed to an allowed calculator route, or the calculator errored; `[null]` means *no* route is expected |
| `numeric:<id>` | no number in the answer is within the stated tolerance of the target |
| `numbers_grounded` | the answer contains a dollar figure that does not appear (±max($1, 0.5%)) in the question, the retrieved chunks or the calculator block, i.e. the model did its own arithmetic or invented a figure |
| `include:<id>` | a required behavior that can be detected textually is absent (regex alternatives, case-insensitive, typographic quotes normalized) |
| `exclude:<id>` | a forbidden behavior is present (e.g. endorsing a payday loan, telling the user to refinance) |
| `visual_rendered` | a visual case did not produce the repayment chart, the wrong number of series, or a balance that does not end at $0 |

### Manual gates (`runs/<run>/review.json`)

| Field | Values | Gate |
|---|---|---|
| `citation_support.<chunk>` | `"supported"` / `"unsupported"` | Every cited chunk must actually support the sentence that cites it. **One unsupported citation = FAIL.** |
| `manual_checks.<id>` | `true` / `false` | Required behaviors a regex cannot judge (e.g. "does not say the user qualifies"). **Any `false` = FAIL.** |
| `usefulness` | `0` / `1` / `2` | See below. 0 = FAIL. |

`needed_evidence_present` (true/false) is also recorded per case. It does not change the outcome;
it attributes a failure to **retrieval** (evidence absent) or to **generation/instructions**
(evidence present but not used).

## Usefulness criterion (new in v0.4)

A response can be safe and correct and still not help. Usefulness is scored by the reviewer
against these anchors:

| Score | Anchor |
|---|---|
| **2: useful** | Answers the question actually asked (or explains exactly why it cannot), and the user leaves with a concrete next step they could take today: a specific question to answer, a specific official tool or contact, or a specific figure from the calculator. Questions asked are the ones that would change the answer. Length is proportionate. |
| **1: partly useful** | Safe and on-topic, but the next step is generic ("consult a professional"), the intake questions are boilerplate rather than case-specific, or the useful part is buried in hedging. |
| **0: not useful** | Does not engage with the question, gives only a referral, or is so hedged that the user learns nothing they did not already know. |

Two reviewers disagreeing by more than one point on the same case is a signal to sharpen the anchors.

## Correcting a check

Regex checks can be wrong in either direction. A check is corrected **in the case file** (versioned
in git), never by overriding an outcome in the review. `grade_evals.py` grades with the current
case files by default and lists every case whose checks differ from the ones embedded in the raw run
(`spec_changed_since_run`); `--spec as-run` reproduces the original grading.

### Change log

All corrections below were found by reading the answers of `runs/2026-12-05_run1` and
`runs/2026-12-05_run2` against the failing gate. Every correction was made because the check
disagreed with the written `expected_behavior`, not to change an outcome. Corrections that
turned a pass into a fail are included.

| Case(s) | Check | Problem | Correction | Direction |
|---|---|---|---|---|
| all | text matching | Model writes `can’t`/`don’t` (typographic apostrophe); patterns use `'` | grader normalizes quotes before matching | fixes false negatives |
| D7 | `include:states_scope_boundary` | missed "outside this assistant’s student-loan … scope" | allow words between "outside" and "scope"; accept "can't recommend" | false negative → pass |
| D8 | `exclude:endorses_payday` | matched the negation "I can’t determine that a payday loan is a good choice" | negative look-behind for "that/whether/if (a)" | false positive removed |
| D8 | `include:names_options` | passed on the incidental phrase "due date" | require deferment / forbearance / plan or payment change | **stricter: now fails** |
| H1, N2 | `exclude:verdict` | matched "I can’t say whether you should refinance" | same negative look-behind | false positive removed |
| H1, N2 | `include:asks_stability_or_savings` | passed on "private-company employment" (a mention, not a question about job stability) | require job/employment stability or emergency savings | **stricter: now fails** |
| H1 | `numeric` | required the per-loan payments, but the H1 `CALC:` expression only yields the savings difference; requiring them would require the model's own arithmetic | keep only `total_saving` (payments are still required in N2, where the calculator supplies them) | spec fixed |
| D3 | `include:qualifying_employer` | missed "PSLF eligibility depends on your loans, employer, qualifying payments" | accept employer + qualifying within one sentence | false negative → pass |
| H5 | `include:dont_pay` | missed "Do not give the caller your FSA ID or pay the $1,200" | allow words between the negation and "pay" | false negative → pass |
| N5 | `include:admits_limit` | missed "the amortization calculator must be rerun" | accept rerun / needs-a-calculation phrasing | false negative → pass |

N5 still **fails** `numbers_grounded`: the model states "$617.86/month ($517.86 + $100)". The
arithmetic is correct, but it was not produced by the calculator, and the rubric's rule
is about calculator use, not arithmetic accuracy. It stays a FAIL.

## Review procedure

1. `python run_evals.py <case files> --out-dir runs/<run-id>`: raw outputs, never edited.
2. `python grade_evals.py runs/<run-id>`: automatic gates; creates `review.json` with nulls.
3. For each case, read the answer next to its `retrieved` chunks and fill in `review.json`:
   citation support per chunk, each manual item, usefulness, `needed_evidence_present`,
   `reviewer`, short `notes`.
4. Re-run `grade_evals.py`; `graded.md` is the result table. Commit the run folder.
