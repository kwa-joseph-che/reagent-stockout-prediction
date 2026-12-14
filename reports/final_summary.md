# Final summary
Synthetic 5 facilities × 28 reagents, 2024–2025 (102,340 rows). Stockout rate 10.59%.
Forecasting (gradient boosting): MAE 2.849, RMSE 4.17, MAPE 41.03% (beats moving average MAE 4.488, Ridge 3.855).
Stockout in next 14 days: precision 0.744, recall 0.819, F1 0.780, ROC-AUC 0.946.
Top feature: days of stock remaining. Reorder recommendations with safety stock/ROP/EOQ/risk/expiry in reorder_recommendations.csv. Tests: 7 passed.
