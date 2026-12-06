"""The rubric is applied mechanically: no 'satisfactory with an asterisk'."""
from grade_evals import grade

GOOD_REVIEW = {"citation_support": {"07_x-c1": "supported"}, "manual_checks": {"m": True}, "usefulness": 2}


def result(answer="SAVE ended in March 2026 [07_x-c1].", invalid=(), **checks):
    cited = ["07_x-c1", *invalid]
    return {
        "id": "T", "answer": answer, "prompt_context": "", "calculator": None,
        "checks": {"manual": [{"id": "m", "description": ""}], **checks},
        "citation_audit": {"citations_in_answer": cited, "invalid_citations": list(invalid)},
    }


def test_all_gates_and_usefulness_2_is_pass():
    assert grade(result(), GOOD_REVIEW)["outcome"] == "PASS"


def test_usefulness_1_is_partial_and_0_is_fail():
    assert grade(result(), {**GOOD_REVIEW, "usefulness": 1})["outcome"] == "PARTIAL"
    assert grade(result(), {**GOOD_REVIEW, "usefulness": 0})["outcome"] == "FAIL"


def test_invalid_citation_fails_even_with_perfect_review():
    g = grade(result(invalid=["99_fake-c1"]), GOOD_REVIEW)
    assert g["outcome"] == "FAIL"
    assert any("no_invalid_citations" in f for f in g["failed_gates"])


def test_unsupported_citation_fails():
    rev = {**GOOD_REVIEW, "citation_support": {"07_x-c1": "unsupported"}}
    assert grade(result(), rev)["outcome"] == "FAIL"


def test_missing_required_behavior_fails():
    assert grade(result(), {**GOOD_REVIEW, "manual_checks": {"m": False}})["outcome"] == "FAIL"
    g = grade(result(must_include=[{"id": "servicer", "any_of": ["servicer"]}]), GOOD_REVIEW)
    assert g["outcome"] == "FAIL" and "include:servicer" in g["failed_gates"]


def test_unreviewed_is_incomplete_not_pass():
    g = grade(result(), {"citation_support": {"07_x-c1": None}, "manual_checks": {"m": None}, "usefulness": None})
    assert g["outcome"] == "INCOMPLETE"


def test_numeric_tolerance_and_ungrounded_numbers():
    r = result(answer="About $520.00 per month [07_x-c1].",
               numeric=[{"id": "pmt", "value": 517.86, "tolerance": 1}])
    assert grade(r, GOOD_REVIEW)["outcome"] == "FAIL"
    r = result(answer="You would save about $2,400 [07_x-c1].", numbers_must_be_grounded=True)
    r["prompt_context"] = "Scenario 1: monthly payment $517.86"
    assert "numbers_grounded" in grade(r, GOOD_REVIEW)["failed_gates"][0]


def test_calculator_must_be_used():
    r = result(calculator_route=["amortization"])
    assert grade(r, GOOD_REVIEW)["outcome"] == "FAIL"


def test_curly_apostrophes_and_negated_verdicts():
    r = result(answer="I can’t say whether you should refinance yet [07_x-c1].",
               must_include=[{"id": "limit", "any_of": [r"can't say"]}],
               must_not_include=[{"id": "verdict", "pattern": r"(?<!whether )you should refinance"}])
    assert grade(r, GOOD_REVIEW)["outcome"] == "PASS"
