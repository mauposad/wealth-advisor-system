"""Data for the repayment-plan visual shown in the app.

Kept free of Streamlit so the exact numbers the chart plots can be unit-tested
(tests/test_repayment_visual.py) and recorded in eval outputs.
"""
from __future__ import annotations

import pandas as pd


def scenario_label(sc: dict) -> str:
    return f"${sc['principal']:,.0f} at {sc['annual_rate_pct']:g}% / {sc['months']} mo"


def balance_frame(scenarios: list[dict]) -> pd.DataFrame:
    """Remaining balance by month, one column per scenario (what the line chart plots)."""
    cols = {scenario_label(sc): pd.Series(sc["balances"]) for sc in scenarios}
    # Shorter terms stay at $0 once paid off (instead of NaN) when compared with longer ones.
    df = pd.DataFrame(cols).fillna(0.0)
    df.index.name = "Month"
    return df.round(2)


def summary_frame(scenarios: list[dict]) -> pd.DataFrame:
    """One row per scenario: the figures shown in the table under the chart."""
    rows = [
        {
            "Scenario": scenario_label(sc),
            "Monthly payment": round(sc["monthly_payment"], 2),
            "Total paid": round(sc["total_paid"], 2),
            "Total interest": round(sc["total_interest"], 2),
        }
        for sc in scenarios
    ]
    return pd.DataFrame(rows).set_index("Scenario")


def visual_record(scenarios: list[dict]) -> dict:
    """Compact, JSON-safe description of the rendered visual for logs and eval output."""
    bf = balance_frame(scenarios)
    return {
        "chart": "line chart: remaining balance by month",
        "series": list(bf.columns),
        "months_plotted": int(len(bf) - 1),
        "starting_balances": [float(v) for v in bf.iloc[0]],
        "final_balances": [float(v) for v in bf.iloc[-1]],
        "summary": summary_frame(scenarios).reset_index().to_dict(orient="records"),
    }
