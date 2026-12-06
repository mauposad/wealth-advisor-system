"""The repayment-plan visual: chart data is correct, and the app actually renders it."""
import pytest
from streamlit.testing.v1 import AppTest

from calculator import route_calculation
from repayment_visual import balance_frame, summary_frame, visual_record

REFI_Q = ("I have $60,000 in Direct Loans at 6.0% with 10 years left. A lender offers me "
          "4.5% fixed for 10 years to refinance. How much would I save?")


def test_balance_frame_one_column_per_scenario():
    calc = route_calculation(REFI_Q)
    bf = balance_frame(calc.scenarios)
    assert list(bf.columns) == ["$60,000 at 6% / 120 mo", "$60,000 at 4.5% / 120 mo"]
    assert len(bf) == 121
    assert (bf.iloc[0] == 60000).all()
    assert bf.iloc[-1].abs().max() < 0.01
    # balance must fall every month for a fully amortizing loan
    assert (bf.diff().iloc[1:] < 0).all().all()
    # the cheaper loan is never above the dearer one
    assert (bf.iloc[:, 1] <= bf.iloc[:, 0] + 0.01).all()


def test_summary_frame_figures():
    sf = summary_frame(route_calculation(REFI_Q).scenarios)
    assert sf["Monthly payment"].tolist() == [666.12, 621.83]
    assert sf["Total interest"].tolist() == pytest.approx([19934.76, 14619.65], abs=0.01)


def test_visual_record_is_json_safe():
    import json
    rec = visual_record(route_calculation(REFI_Q).scenarios)
    json.dumps(rec)
    assert rec["months_plotted"] == 120 and rec["final_balances"] == [0.0, 0.0]


def _run_app(monkeypatch, question):
    monkeypatch.setenv("LLM_BACKEND", "mock")
    at = AppTest.from_file("../app.py", default_timeout=60).run()
    at.chat_input[0].set_value(question).run()
    assert not at.exception
    return at


def _element_types(at):
    out = []
    def walk(node):
        children = getattr(node, "children", None)
        if isinstance(children, dict):
            for c in children.values():
                out.append(getattr(c, "type", ""))
                walk(c)
    walk(at._tree)
    return out


def test_app_renders_chart_and_table_for_repayment_question(monkeypatch):
    at = _run_app(monkeypatch, REFI_Q)
    types = _element_types(at)
    assert "vega_lite_chart" in types, types
    table = at.dataframe[0].value
    assert table["Monthly payment"].tolist() == [666.12, 621.83]
    assert any("Repayment plan" in m.value for m in at.markdown)


def test_app_renders_no_chart_without_loan_figures(monkeypatch):
    at = _run_app(monkeypatch, "Can I get my loans forgiven?")
    assert "vega_lite_chart" not in _element_types(at)


def test_shorter_term_stays_at_zero_in_term_comparison():
    calc = route_calculation("My student loan balance is $40,000 at 6.5%. Show me 10 years versus 20 years.")
    bf = balance_frame(calc.scenarios)
    assert len(bf) == 241 and not bf.isna().any().any()
    assert (bf.iloc[120:, 0] == 0).all()
    assert visual_record(calc.scenarios)["final_balances"] == [0.0, 0.0]
