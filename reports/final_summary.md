# Final summary
Synthetic 5 facilities × 28 reagents, 2024–2025 (102,340 rows). Stockout rate 10.59%.
Forecasting (gradient boosting): MAE 2.849, RMSE 4.17, MAPE 41.03% (beats moving average MAE 4.488, Ridge 3.855).
Stockout in next 14 days: precision 0.744, recall 0.819, F1 0.780, ROC-AUC 0.946.
Top feature: days of stock remaining. Reorder recommendations with safety stock/ROP/EOQ/risk/expiry in reorder_recommendations.csv. Tests: 7 passed.

## Professionalisation update (15 Dec 2026)
Dashboard rebuilt: executive summary, 8 KPIs, date/facility/reagent/risk filters, trends, facility/reagent ranking, reorder + expiry watch, model performance, data-quality audit, methodology and 7 CSV downloads (`src/analysis.py`, tested). Verified: 10,836 stock-out days (10.59%), 162,095 unmet tests (10.3%), mean lead time 13.6 days, reorder risk 37 High / 37 Medium / 66 Low. Tests: 11 passed; Streamlit AppTest no exceptions. Synthetic data only.
