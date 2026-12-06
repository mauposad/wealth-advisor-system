# How the corpus source summaries are checked

The four indexed corpus files (`corpus/07`–`10`) are **summaries** written from primary sources
(Federal Student Aid, IRS, Federal Reserve). The model may only say what these summaries say, so
an error in a summary becomes a confidently cited error in an answer. This file documents how
each summary is checked against its source and records the result claim by claim.

## Method

1. **Provenance (automatic).** `tests/test_sources.py` fails if an indexed corpus file lacks a
   `Source:` line, a source URL, or an access/publication date, or if a row below names a chunk ID
   that no longer exists (e.g. after the corpus is edited and re-chunked).
2. **Claim extraction.** Every chunk that contains a checkable fact (number, date, threshold,
   eligibility rule, deadline) is listed below with the fact in short form. Chunks that are only
   author guidance ("an assistant should ask…") are marked *guidance* and are not checked
   against a source, because they state no external fact.
3. **Side-by-side check.** Open the source URL named in the file header and find the passage that
   supports the claim. Record:
   * **Status**: `match` (source says the same thing), `paraphrase-ok` (reworded, meaning
     unchanged), `mismatch` (source differs: fix the corpus), `not-found` (cannot locate: the
     claim is removed or marked unverified in the corpus);
   * **Source passage**: a short quote or the section heading where it was found;
   * **Checked by / date**.
4. **Specific risks to look for**, all of which arise in this corpus:
   * *Dates and tax years*: thresholds are year-specific (09-c2, 09-c9). Confirm the year in
     the summary matches the year in the source.
   * *Hedges dropped*: a source "may" or "generally" must not become "will" (07-c2, 09-c5).
   * *Scope creep*: a summary must not add a conclusion that the source does not contain
     (e.g. 08-c6 "can leave no remaining balance to forgive" is an inference: label it).
   * *Population vs. individual*: SHED statistics (10-*) describe surveys, not a borrower.
5. **On a mismatch**, fix the corpus file, re-run `python smoke_test.py` and the evaluation, and
   note the corpus fingerprint change (it appears in every `run_manifest.json`).

## Claim ledger

Status values: `not yet checked` until a person fills the row in.

| Chunk | Claim (short form) | Source | Status | Source passage | Checked by / date |
|---|---|---|---|---|---|
| 07_student_loan_repayment_plans_2026-c2 | Court order ended SAVE in March 2026; SAVE borrowers generally must choose another plan | FSA SAVE FAQs | not yet checked | | |
| 07_student_loan_repayment_plans_2026-c3 | Servicer sends notice; 90 days to choose; then a final 30-day notice | FSA SAVE FAQs | not yet checked | | |
| 07_student_loan_repayment_plans_2026-c4 | No choice → Standard (no loan on/after 7/1/2026) or Tiered Standard | FSA SAVE FAQs | not yet checked | | |
| 07_student_loan_repayment_plans_2026-c6 | Fixed options by disbursement date; RAP for Direct Loans regardless of date; Parent PLUS not IDR-eligible | FSA SAVE FAQs | not yet checked | | |
| 07_student_loan_repayment_plans_2026-c7 | Loans all on/after 7/1/2026 → RAP is the available IDR plan | FSA SAVE FAQs | not yet checked | | |
| 07_student_loan_repayment_plans_2026-c8 | Repayment Calculator estimates payments; lower payment can raise total interest | FSA SAVE FAQs | not yet checked | | |
| 07_student_loan_repayment_plans_2026-c9 | Tiered Standard terms: 10/15/20/25 years by balance (<$25k/<$50k/<$100k/above) | FSA SAVE FAQs | not yet checked | | |
| 07_student_loan_repayment_plans_2026-c10 | RAP interest subsidy and matching principal payment | FSA SAVE FAQs | not yet checked | | |
| 07_student_loan_repayment_plans_2026-c11 | Pending SAVE applications denied; processing forbearance up to 60 days | FSA SAVE FAQs | not yet checked | | |
| 07_student_loan_repayment_plans_2026-c12 | Plan change keeps PSLF/IDR credit; SAVE forbearance time gets no credit | FSA SAVE FAQs | not yet checked | | |
| 08_public_service_loan_forgiveness_2026-c2 | 120 qualifying payments, full-time qualifying employer, need not be consecutive | FSA PSLF page | not yet checked | | |
| 08_public_service_loan_forgiveness_2026-c4 | Qualifying payment definition (pre-7/1/2026 loans); IDR incl. RAP qualifies | FSA PSLF page | not yet checked | | |
| 08_public_service_loan_forgiveness_2026-c5 | RAP + post-7/1/2026 loan: only full, on-time payments qualify | FSA PSLF page | not yet checked | | |
| 08_public_service_loan_forgiveness_2026-c6 | Tiered Standard payments do not qualify for PSLF (second sentence is an inference: label) | FSA PSLF page | not yet checked | | |
| 08_public_service_loan_forgiveness_2026-c7 | SAVE forbearance time does not count toward PSLF | FSA PSLF page | not yet checked | | |
| 08_public_service_loan_forgiveness_2026-c8 | PSLF buyback for some borrowers with 120 months of employment | FSA PSLF page | not yet checked | | |
| 08_public_service_loan_forgiveness_2026-c9 | Consolidation can affect credited payments; certify employment first | FSA PSLF page | not yet checked | | |
| 09_student_loan_tax_rules_2026-c2 | TY2025: deduct lesser of $2,500 or interest paid; phaseout $85k–$100k / $170k–$200k MFJ | IRS Pub. 970 (2025) | not yet checked | | |
| 09_student_loan_tax_rules_2026-c3 | Adjustment to income; not MFS; not a dependent | IRS Pub. 970 (2025) | not yet checked | | |
| 09_student_loan_tax_rules_2026-c4 | Exclusions incl. employer-paid interest after March 27, 2020 | IRS Pub. 970 (2025) | not yet checked | | |
| 09_student_loan_tax_rules_2026-c5 | Canceled debt generally taxable; public-service exclusions exist | IRS Pub. 970 (2025) | not yet checked | | |
| 09_student_loan_tax_rules_2026-c6 | ARPA discharge treatment applied 2021–2025 | IRS Pub. 970 (2025) | not yet checked | | |
| 09_student_loan_tax_rules_2026-c7 | NHSC and state health-service repayment assistance tax-free | IRS Pub. 970 (2025) | not yet checked | | |
| 09_student_loan_tax_rules_2026-c8 | Section 127 can pay principal or interest tax-free | IRS Section 127 FAQ | not yet checked | | |
| 09_student_loan_tax_rules_2026-c9 | $5,250 combined annual exclusion through 2026; inflation-adjusted after 2026; no carry-forward | IRS Section 127 FAQ | not yet checked | | |
| 10_household_finances_shed_2026-c1 | 2025 SHED fielded Oct 2025, ~13,000 adults | Fed SHED 2025 | not yet checked | | |
| 10_household_finances_shed_2026-c2 | 58% prices worsened finances; 16% did not pay all bills; 59% major unexpected expense | Fed SHED 2025 | not yet checked | | |
| 10_household_finances_shed_2026-c4 | Ages 18–29: 47% received help; 49% under 30 lived with a parent | Fed SHED 2025 | not yet checked | | |
| 10_household_finances_shed_2026-c5 | Summary has no single 30–45 finding | Fed SHED 2025 | not yet checked | | |
| 10_household_finances_shed_2026-c6 | 23% of borrowers had payment difficulty; >¾ cite affordability | Fed SHED 2025 | not yet checked | | |

Guidance-only chunks (no external fact to check): 07-c1, 07-c5, 08-c1, 08-c3, 09-c1, 09-c10,
10-c3, 10-c7.
