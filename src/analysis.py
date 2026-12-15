"""Reusable, tested analytics for the reagent stock-out dashboard.

All data are synthetic. Functions operate on the daily inventory frame
produced by :mod:`src.data_generation` and the reorder table produced by
:mod:`src.train`, so the Streamlit app contains presentation logic only.
"""
from __future__ import annotations

import pandas as pd

NUMERIC_COLUMNS = [
    "tests_performed", "consumption", "unmet_demand", "stock_on_hand",
    "deliveries_received", "supplier_lead_time_days", "unit_cost_usd",
    "expired_units", "stockout",
]


def kpis(df: pd.DataFrame, rec: pd.DataFrame | None = None) -> dict:
    """Headline indicators for a (filtered) daily inventory frame."""
    if df.empty:
        return {k: 0 for k in (
            "records", "facilities", "reagents", "stockout_days",
            "stockout_rate_pct", "consumption", "tests_performed",
            "unmet_demand", "unmet_rate_pct", "expired_units",
            "expired_value_usd", "mean_lead_time_days", "high_risk_items",
            "reorder_value_usd")}
    tests = float(df["tests_performed"].sum())
    out = {
        "records": int(len(df)),
        "facilities": int(df["facility"].nunique()),
        "reagents": int(df["reagent"].nunique()),
        "stockout_days": int(df["stockout"].sum()),
        "stockout_rate_pct": round(float(df["stockout"].mean() * 100), 2),
        "consumption": int(df["consumption"].sum()),
        "tests_performed": int(tests),
        "unmet_demand": int(df["unmet_demand"].sum()),
        "unmet_rate_pct": round(float(df["unmet_demand"].sum() / tests * 100), 2) if tests else 0.0,
        "expired_units": int(df["expired_units"].sum()),
        "expired_value_usd": round(float((df["expired_units"] * df["unit_cost_usd"]).sum()), 2),
        "mean_lead_time_days": round(float(df["supplier_lead_time_days"].mean()), 1),
        "high_risk_items": 0,
        "reorder_value_usd": 0.0,
    }
    if rec is not None and not rec.empty:
        out["high_risk_items"] = int((rec["risk"] == "High").sum())
        out["reorder_value_usd"] = round(
            float((rec["recommended_order_qty"] * rec["unit_cost_usd"]).sum()), 2)
    return out


def monthly_trends(df: pd.DataFrame) -> pd.DataFrame:
    """Monthly consumption, demand, unmet demand and stock-out rate."""
    if df.empty:
        return pd.DataFrame(columns=["month", "consumption", "tests_performed",
                                     "unmet_demand", "stockout_rate_pct"])
    d = df.copy()
    d["month"] = d["date"].dt.to_period("M").dt.to_timestamp()
    out = d.groupby("month").agg(
        consumption=("consumption", "sum"),
        tests_performed=("tests_performed", "sum"),
        unmet_demand=("unmet_demand", "sum"),
        stockout_rate_pct=("stockout", lambda s: round(float(s.mean() * 100), 2)),
    ).reset_index()
    return out


def facility_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Per-facility stock-out burden, ranked worst first."""
    if df.empty:
        return pd.DataFrame()
    out = df.groupby("facility").agg(
        records=("stockout", "size"),
        stockout_days=("stockout", "sum"),
        stockout_rate_pct=("stockout", lambda s: round(float(s.mean() * 100), 2)),
        consumption=("consumption", "sum"),
        unmet_demand=("unmet_demand", "sum"),
        expired_units=("expired_units", "sum"),
        mean_lead_time_days=("supplier_lead_time_days", "mean"),
    ).reset_index()
    out["mean_lead_time_days"] = out["mean_lead_time_days"].round(1)
    return out.sort_values("stockout_rate_pct", ascending=False).reset_index(drop=True)


def reagent_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Per-reagent stock-out burden, ranked worst first."""
    if df.empty:
        return pd.DataFrame()
    out = df.groupby("reagent").agg(
        records=("stockout", "size"),
        stockout_days=("stockout", "sum"),
        stockout_rate_pct=("stockout", lambda s: round(float(s.mean() * 100), 2)),
        consumption=("consumption", "sum"),
        unmet_demand=("unmet_demand", "sum"),
        expired_units=("expired_units", "sum"),
    ).reset_index()
    return out.sort_values("stockout_rate_pct", ascending=False).reset_index(drop=True)


def risk_summary(rec: pd.DataFrame) -> pd.DataFrame:
    """Count and order value by reorder risk level (High/Medium/Low)."""
    if rec.empty:
        return pd.DataFrame(columns=["risk", "items", "order_qty", "order_value_usd"])
    r = rec.copy()
    r["order_value_usd"] = r["recommended_order_qty"] * r["unit_cost_usd"]
    out = r.groupby("risk").agg(
        items=("reagent", "size"),
        order_qty=("recommended_order_qty", "sum"),
        order_value_usd=("order_value_usd", "sum"),
    ).reset_index()
    order = {"High": 0, "Medium": 1, "Low": 2}
    out["_o"] = out["risk"].map(order).fillna(3)
    return out.sort_values("_o").drop(columns="_o").reset_index(drop=True)


def expiry_watch(rec: pd.DataFrame, within_days: int = 90) -> pd.DataFrame:
    """Items expiring soon relative to days of stock on hand."""
    if rec.empty:
        return rec.copy()
    out = rec[rec["days_to_expiry"] <= within_days].copy()
    out["expiry_alert"] = [
        "Expiring before use" if dos > dte else "Use / redistribute soon"
        for dos, dte in zip(out["days_of_stock"], out["days_to_expiry"])]
    return out.sort_values("days_to_expiry").reset_index(drop=True)


def data_quality_summary(df: pd.DataFrame) -> dict:
    """Logical-consistency audit of the daily inventory frame."""
    if df.empty:
        return {"records": 0}
    numeric = [c for c in NUMERIC_COLUMNS if c in df.columns]
    return {
        "records": int(len(df)),
        "duplicate_facility_reagent_days": int(
            df.duplicated(["date", "facility", "reagent"]).sum()),
        "missing_values": int(df.isna().sum().sum()),
        "negative_values": int((df[numeric] < 0).sum().sum()),
        "consumption_exceeds_demand": int(
            (df["consumption"] > df["tests_performed"]).sum()),
        "stockout_with_stock_on_hand": int(
            ((df["stockout"] == 1) & (df["stock_on_hand"] > 0)).sum()),
        "unmet_demand_mismatch": int(
            (df["unmet_demand"] != df["tests_performed"] - df["consumption"]).sum()),
    }
