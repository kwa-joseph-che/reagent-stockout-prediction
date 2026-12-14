"""Streamlit dashboard: streamlit run app/streamlit_app.py"""
import pandas as pd, streamlit as st, plotly.express as px
st.set_page_config(page_title="Reagent Stockout Prediction",layout="wide")
st.title("Laboratory Reagent Stockout Prediction and Prevention")
st.caption("Synthetic data only - demonstration portfolio project")
df=pd.read_csv("data/processed/features.csv",parse_dates=["date"])
rec=pd.read_csv("reports/reorder_recommendations.csv")
fac=st.sidebar.multiselect("Facility",sorted(df.facility.unique()),default=sorted(df.facility.unique()))
rea=st.sidebar.multiselect("Reagent",sorted(df.reagent.unique()),default=sorted(df.reagent.unique())[:8])
d=df[df.facility.isin(fac)&df.reagent.isin(rea)]
st.metric("Stockout rate %",round(d.stockout.mean()*100,2))
st.plotly_chart(px.line(d.groupby("date").consumption.sum().reset_index(),x="date",y="consumption",title="Consumption"),use_container_width=True)
st.subheader("Reorder recommendations / risk / expiry alerts")
st.dataframe(rec[rec.facility.isin(fac)].sort_values("days_of_stock"),use_container_width=True)
st.download_button("Download reorder CSV",rec.to_csv(index=False),"reorder_recommendations.csv","text/csv")
