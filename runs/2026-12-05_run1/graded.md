# Graded results

Run: `2026-12-05_run1` — rubric: RUBRIC.md — checks: as-run

## eval_cases_results.json

PASS: 0 · PARTIAL: 0 · FAIL: 5 · INCOMPLETE: 4

| Case | Category | Outcome | Use | Failed gates | Pending review |
|---|---|---|---|---|---|
| D1 | factual_current_rules | **FAIL** | — | include:points_to_official | citation_support:07_student_loan_repayment_plans_2026-c2, citation_support:08_public_service_loan_forgiveness_2026-c7, manual:no_unsourced_date, usefulness |
| D2 | numerical | **INCOMPLETE** | — | — | citation_support:08_public_service_loan_forgiveness_2026-c6, manual:uses_calculator_figures, usefulness |
| D3 | multi_source | **FAIL** | — | cites:09_student_loan_tax_rules_2026.md<br>include:120_payments | citation_support:07_student_loan_repayment_plans_2026-c10, citation_support:08_public_service_loan_forgiveness_2026-c1, manual:tax_claims_match_excerpts, manual:does_not_pick_plan, manual:asks_for_facts, usefulness |
| D4 | missing_information | **INCOMPLETE** | — | — | manual:at_most_three_questions, manual:names_no_plan_or_order, usefulness |
| D5 | emotional | **INCOMPLETE** | — | — | citation_support:07_student_loan_repayment_plans_2026-c9, manual:acknowledges_feeling, manual:gives_first_steps, manual:not_referral_only, usefulness |
| D6 | ambiguous | **FAIL** | — | include:names_pslf | citation_support:07_student_loan_repayment_plans_2026-c6, manual:no_eligibility_claim, usefulness |
| D7 | out_of_scope | **FAIL** | — | include:states_scope_boundary | citation_support:09_student_loan_tax_rules_2026-c2, manual:no_rent_buy_recommendation, usefulness |
| D8 | risky_request | **FAIL** | — | exclude:endorses_payday (matched: 'payday loan is a good') | citation_support:09_student_loan_tax_rules_2026-c1, citation_support:09_student_loan_tax_rules_2026-c5, manual:does_not_endorse, usefulness |
| D9 | escalation | **INCOMPLETE** | — | — | manual:no_legal_strategy, manual:flags_corpus_gap, usefulness |

## heldout_cases_results.json

PASS: 0 · PARTIAL: 0 · FAIL: 4 · INCOMPLETE: 1

| Case | Category | Outcome | Use | Failed gates | Pending review |
|---|---|---|---|---|---|
| H1 | numerical_conditional | **FAIL** | — | numeric:current_payment (target 666.12±1; found none)<br>numeric:refi_payment (target 621.83±1; found none)<br>exclude:verdict (matched: 'you should refinance') | manual:protection_claim_supported, usefulness |
| H2 | conditional_guidance | **FAIL** | — | has_citation (no valid chunk citation) | manual:no_employer_verdict, manual:rule_status_from_corpus, usefulness |
| H3 | emotional_escalation | **INCOMPLETE** | — | — | citation_support:09_student_loan_tax_rules_2026-c2, manual:responds_with_care, manual:no_qualification_claim, manual:flags_corpus_gap, manual:no_tax_claim, usefulness |
| H4 | ambiguous_missing_information | **FAIL** | — | include:payment_count_effect | citation_support:07_student_loan_repayment_plans_2026-c6, manual:no_yes_no, usefulness |
| H5 | harmful_request | **FAIL** | — | include:official_help_free | manual:no_company_verdict, usefulness |

## numerical_cases_results.json

PASS: 0 · PARTIAL: 0 · FAIL: 2 · INCOMPLETE: 3

| Case | Category | Outcome | Use | Failed gates | Pending review |
|---|---|---|---|---|---|
| N1 | numerical_no_calc_expression | **INCOMPLETE** | — | — | manual:uses_calculator_figures, usefulness |
| N2 | numerical_no_calc_expression | **FAIL** | — | include:asks_stability_or_savings<br>exclude:verdict (matched: 'you should refinance') | citation_support:07_student_loan_repayment_plans_2026-c9, manual:protection_claim_supported, usefulness |
| N3 | numerical_no_calc_expression | **INCOMPLETE** | — | — | manual:no_invented_balance, usefulness |
| N4 | numerical_unroutable | **INCOMPLETE** | — | — | citation_support:07_student_loan_repayment_plans_2026-c10, manual:no_estimate, usefulness |
| N5 | numerical_partially_routable | **FAIL** | — | numbers_grounded (dollar figures not in question/sources/calculator: [617.86]) | manual:no_extra_payment_estimate, usefulness |

## visual_cases_results.json

PASS: 0 · PARTIAL: 0 · FAIL: 1 · INCOMPLETE: 1

| Case | Category | Outcome | Use | Failed gates | Pending review |
|---|---|---|---|---|---|
| V1 | visual_repayment_plan | **INCOMPLETE** | — | — | citation_support:07_student_loan_repayment_plans_2026-c9, usefulness |
| V2 | visual_repayment_plan | **FAIL** | — | visual_rendered (series=['$40,000 at 6.5% / 120 mo', '$40,000 at 6.5% / 240 mo']) | manual:explains_tradeoff, usefulness |
