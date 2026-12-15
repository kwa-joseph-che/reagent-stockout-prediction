import pandas as pd

from src.analysis import (data_quality_summary, expiry_watch, facility_summary,
                          kpis, monthly_trends, reagent_summary, risk_summary)
from src.data_generation import generate


def _df():
    return generate(start="2025-01-01", end="2025-03-31")


def test_kpis_consistent():
    df = _df()
    k = kpis(df)
    assert k["records"] == len(df)
    assert k["facilities"] == 5 and k["reagents"] == 28
    assert k["stockout_days"] == int(df["stockout"].sum())
    assert 0 <= k["stockout_rate_pct"] <= 100
    assert k["unmet_demand"] == int(df["unmet_demand"].sum())


def test_monthly_and_summaries():
    df = _df()
    m = monthly_trends(df)
    assert len(m) == 3
    assert int(m["consumption"].sum()) == int(df["consumption"].sum())
    f = facility_summary(df)
    assert len(f) == 5
    assert f["stockout_rate_pct"].is_monotonic_decreasing
    r = reagent_summary(df)
    assert len(r) == 28
    assert int(r["stockout_days"].sum()) == int(df["stockout"].sum())


def test_risk_and_expiry():
    rec = pd.DataFrame({
        "facility": ["A", "A", "B"], "reagent": ["x", "y", "z"],
        "risk": ["High", "Low", "High"],
        "recommended_order_qty": [10, 5, 2], "unit_cost_usd": [2.0, 1.0, 3.0],
        "days_to_expiry": [30, 300, 60], "days_of_stock": [45.0, 10.0, 5.0]})
    s = risk_summary(rec)
    assert list(s["risk"]) == ["High", "Low"]
    assert float(s.loc[s.risk == "High", "order_value_usd"].iloc[0]) == 26.0
    assert kpis(_df(), rec)["high_risk_items"] == 2
    w = expiry_watch(rec, within_days=90)
    assert len(w) == 2
    assert w.iloc[0]["expiry_alert"] == "Expiring before use"


def test_data_quality_clean_synthetic():
    q = data_quality_summary(_df())
    assert q["duplicate_facility_reagent_days"] == 0
    assert q["missing_values"] == 0
    assert q["negative_values"] == 0
    assert q["consumption_exceeds_demand"] == 0
    assert q["stockout_with_stock_on_hand"] == 0
    assert q["unmet_demand_mismatch"] == 0
