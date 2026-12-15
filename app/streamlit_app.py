"""Forecasting Laboratory Reagent Stock-Outs and Prevention Systems.

Run: streamlit run app/streamlit_app.py
Synthetic data only - demonstration portfolio project.
"""
import json
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.analysis import (data_quality_summary, expiry_watch, facility_summary,
                          kpis, monthly_trends, reagent_summary, risk_summary)

st.set_page_config(page_title="Reagent Stock-Out Forecasting", layout="wide",
                   page_icon="🧪")
st.title("🧪 Forecasting Laboratory Reagent Stock-Outs and Prevention Systems")
st.warning("Synthetic-data disclaimer: all records are simulated for "
           "demonstration. No real patient or facility data are used; do not "
           "use for clinical or procurement decisions.")


@st.cache_data
def load():
    df = pd.read_csv(ROOT / "data/raw/synthetic_inventory.csv",
                     parse_dates=["date", "expiry_date"])
    rec = pd.read_csv(ROOT / "reports/reorder_recommendations.csv")
    metrics = json.loads((ROOT / "reports/metrics.json").read_text())
    return df, rec, metrics


df, rec, metrics = load()

st.sidebar.header("Filters")
dmin, dmax = df["date"].min().date(), df["date"].max().date()
date_range = st.sidebar.date_input("Date range", (dmin, dmax),
                                   min_value=dmin, max_value=dmax)
facilities = st.sidebar.multiselect(
    "Facility", sorted(df["facility"].unique()),
    default=sorted(df["facility"].unique()))
reagents = st.sidebar.multiselect(
    "Reagent", sorted(df["reagent"].unique()),
    default=sorted(df["reagent"].unique()))
risk_levels = st.sidebar.multiselect(
    "Reorder risk", ["High", "Medium", "Low"], default=["High", "Medium", "Low"])

start, end = (date_range if len(date_range) == 2 else (dmin, dmax))
d = df[(df["date"].dt.date >= start) & (df["date"].dt.date <= end)
       & df["facility"].isin(facilities) & df["reagent"].isin(reagents)]
r = rec[rec["facility"].isin(facilities) & rec["reagent"].isin(reagents)
        & rec["risk"].isin(risk_levels)]

if d.empty:
    st.error("No records match the selected filters.")
    st.stop()

k = kpis(d, r)
cls = metrics["classification"]
fc = metrics["forecasting"]["Gradient boosting (HistGB)"]

st.subheader("Executive summary")
st.write(
    f"Across **{k['facilities']} facilities** and **{k['reagents']} reagents** "
    f"({k['records']:,} facility-reagent-days), the simulated stock-out rate is "
    f"**{k['stockout_rate_pct']:.2f}%** ({k['stockout_days']:,} stock-out days), "
    f"leaving **{k['unmet_demand']:,} tests ({k['unmet_rate_pct']:.1f}% of demand)** "
    f"unmet. The 14-day stock-out classifier reaches ROC-AUC **{cls['ROC_AUC']}** "
    f"(recall {cls['recall']}), and **{k['high_risk_items']}** facility-reagent "
    f"items are currently High risk for reorder.")

cols = st.columns(4)
cols[0].metric("Facilities / reagents", f"{k['facilities']} / {k['reagents']}")
cols[1].metric("Stock-out rate", f"{k['stockout_rate_pct']:.2f}%",
               f"{k['stockout_days']:,} days")
cols[2].metric("Unmet demand", f"{k['unmet_demand']:,}",
               f"{k['unmet_rate_pct']:.1f}% of tests")
cols[3].metric("High-risk reorder items", k["high_risk_items"])
cols = st.columns(4)
cols[0].metric("Consumption (units)", f"{k['consumption']:,}")
cols[1].metric("Expired units", f"{k['expired_units']:,}",
               f"US${k['expired_value_usd']:,.0f}")
cols[2].metric("Mean supplier lead time", f"{k['mean_lead_time_days']} days")
cols[3].metric("Recommended order value", f"US${k['reorder_value_usd']:,.0f}")

tab_trends, tab_rank, tab_reorder, tab_model, tab_dq, tab_method = st.tabs([
    "📈 Trends", "🏥 Facility & reagent ranking", "🚨 Reorder & expiry alerts",
    "🤖 Model performance", "🧹 Data quality", "📘 Methodology & downloads"])

with tab_trends:
    m = monthly_trends(d)
    st.plotly_chart(px.line(
        m, x="month", y=["consumption", "tests_performed", "unmet_demand"],
        title="Monthly demand, consumption and unmet demand (synthetic)"),
        width="stretch")
    st.plotly_chart(px.line(
        m, x="month", y="stockout_rate_pct",
        title="Monthly stock-out rate (% of facility-reagent-days)"),
        width="stretch")
    st.dataframe(m, width="stretch")

with tab_rank:
    fac = facility_summary(d)
    rea = reagent_summary(d)
    st.plotly_chart(px.bar(
        fac, x="stockout_rate_pct", y="facility", orientation="h",
        title="Stock-out rate by facility (%)"), width="stretch")
    st.dataframe(fac, width="stretch")
    st.plotly_chart(px.bar(
        rea.head(12).iloc[::-1], x="stockout_rate_pct", y="reagent",
        orientation="h", title="Highest stock-out rate reagents (%)"),
        width="stretch")
    st.dataframe(rea, width="stretch")

with tab_reorder:
    st.plotly_chart(px.bar(
        risk_summary(r), x="risk", y="items", color="risk",
        title="Reorder items by risk level"), width="stretch")
    st.subheader("Reorder recommendations (safety stock / ROP / EOQ)")
    st.dataframe(r.sort_values("days_of_stock"), width="stretch")
    st.subheader("Expiry watch (within 90 days to expiry)")
    watch = expiry_watch(r, within_days=90)
    if watch.empty:
        st.success("No filtered items expire within 90 days.")
    else:
        st.dataframe(watch, width="stretch")

with tab_model:
    st.write("Time-based train/test split (last 20% held out; lag/rolling "
             "features are shifted to prevent leakage).")
    fmet = pd.DataFrame(metrics["forecasting"]).T.reset_index(names="model")
    st.subheader("Demand forecasting")
    st.dataframe(fmet, width="stretch")
    st.write(f"Best model: gradient boosting, MAE **{fc['MAE']}**, "
             f"RMSE **{fc['RMSE']}**, MAPE **{fc['MAPE_pct']}%** "
             "(MAPE is inflated by low-count reagents; MAE is the "
             "operationally meaningful metric).")
    st.subheader("Stock-out within 14 days (classification)")
    st.dataframe(pd.DataFrame([cls]), width="stretch")
    imp = pd.DataFrame(metrics["top_features"],
                       columns=["feature", "permutation_importance"])
    st.plotly_chart(px.bar(
        imp.iloc[::-1], x="permutation_importance", y="feature",
        orientation="h", title="Top predictors (permutation importance)"),
        width="stretch")

with tab_dq:
    q = data_quality_summary(d)
    st.dataframe(pd.DataFrame(
        [{"check": key.replace("_", " "), "count": value}
         for key, value in q.items()]), width="stretch")
    st.caption("Checks: duplicates, missing/negative values, consumption "
               "exceeding demand, stock-out flagged with stock on hand, and "
               "unmet-demand arithmetic.")

with tab_method:
    st.markdown("""
**Indicators.** Stock-out rate = stock-out facility-reagent-days divided by
all facility-reagent-days. Unmet rate = unmet demand divided by tests
demanded. Days of stock = stock on hand divided by 14-day rolling mean use.

**Inventory rules.** Safety stock = 1.65 x daily SD x sqrt(lead time);
reorder point = mean daily use x lead time + safety stock;
order quantity = max(EOQ, reorder point - stock on hand).
Risk: High if days of stock <= lead time, Medium if <= 2x lead time, else Low.

**Models.** HistGradientBoosting forecaster and 14-day stock-out classifier
(scikit-learn), benchmarked against a 7-day moving average and Ridge.
""")
    downloads = {
        "filtered_inventory.csv": d,
        "monthly_trends.csv": monthly_trends(d),
        "facility_summary.csv": facility_summary(d),
        "reagent_summary.csv": reagent_summary(d),
        "reorder_recommendations_filtered.csv": r,
        "expiry_watch.csv": expiry_watch(r, within_days=90),
        "kpi_report.csv": pd.DataFrame([k]),
    }
    for name, frame in downloads.items():
        st.download_button(f"Download {name}",
                           frame.to_csv(index=False), name, "text/csv",
                           key=name)

st.caption("Built by Kwa Joseph Che - MPH, BSc Medical Laboratory Sciences - "
           "Python - SQL - Power BI - DHIS2")
