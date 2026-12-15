# Forecasting Laboratory Reagent Stock-Outs and Prevention Systems

[![CI](https://github.com/kwa-joseph-che/reagent-stockout-prediction/actions/workflows/ci.yml/badge.svg)](https://github.com/kwa-joseph-che/reagent-stockout-prediction/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.11-blue) ![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-orange) ![Streamlit](https://img.shields.io/badge/Streamlit-dashboard-red) ![License](https://img.shields.io/badge/License-MIT-green)

**Repository:** https://github.com/kwa-joseph-che/reagent-stockout-prediction

> **Synthetic-data disclaimer:** All records are simulated (seed 42, `src/data_generation.py`) for demonstration. This project contains no real patient or facility data and must not be used for clinical or procurement decisions.

## Overview
An end-to-end data science system that forecasts laboratory reagent demand, predicts stock-outs within the next 14 days, and recommends when and how much to reorder — built for hospital laboratory networks in low-resource settings. It monitors **5 synthetic facilities x 28 reagents** daily over **2024-01-01 to 2025-12-31** (102,340 facility-reagent-days).

## Problem and objectives
Reagent stock-outs delay diagnoses (malaria, HIV, TB, blood grouping) and disrupt patient care, while overstocking wastes scarce funds through expiry. Facilities often reorder reactively, with variable supplier lead times and seasonal demand (e.g. malaria peaks in the rainy season). Objectives: (1) forecast daily demand, (2) flag stock-outs 14 days ahead, (3) convert predictions into safety-stock / reorder-point / EOQ order recommendations with expiry watch.

## Key findings (synthetic data, verified from `reports/metrics.json`)
- Stock-out rate **10.59%** of facility-reagent-days (10,836 stock-out days); **162,095 tests (10.3% of demand)** unmet; 5,876 expired units (~US$15,197).
- Mean supplier lead time **13.6 days**. Highest stock-out reagents: viral load (12.7%), CD4 (12.6%), pregnancy test (12.3%), HIV test kit (12.2%).
- **Demand forecasting** (time-based split, last 20% held out): gradient boosting MAE **2.849**, RMSE **4.17**, MAPE **41.0%** — vs 7-day moving average MAE 4.488 and Ridge MAE 3.855. MAPE is inflated by low-count reagents; MAE is the operationally meaningful metric.
- **Stock-out classification (next 14 days)**: precision **0.744**, recall **0.819**, F1 **0.780**, ROC-AUC **0.946**.
- Top predictor by permutation importance: **days of stock remaining**, then 30/14-day rolling consumption and seasonality — clinically intuitive and actionable.
- Current reorder table (140 facility-reagent items): **37 High, 37 Medium, 66 Low** risk; recommended order value ~US$265,508.

## Features
Executive summary and 8 KPIs; date/facility/reagent/risk filters; monthly demand-consumption-unmet and stock-out trends; facility and reagent ranking; reorder recommendations with safety stock, reorder point, EOQ quantity and risk; expiry watch (within 90 days); model-performance tab with benchmarks and feature importance; data-quality audit; methodology in-app; 7 downloadable CSVs (filtered data, trends, facility/reagent summaries, reorder list, expiry watch, KPI report).

## Screenshots
![Monthly trends](docs/screenshots/trends.png)
![Stock-out rate by reagent](docs/screenshots/stockout_by_reagent.png)
![Reorder risk](docs/screenshots/reorder_risk.png)

## Dataset and data dictionary
Synthetic daily demand, consumption, unmet demand, stock on hand, deliveries, supplier lead times, expiry dates, unit costs, seasonality, demand spikes, supply delays and stock-out events. Full definitions in [`data/data_dictionary.md`](data/data_dictionary.md). Raw data: `data/raw/synthetic_inventory.csv`; engineered features: `data/processed/features.csv`.

## Methodology
```mermaid
flowchart LR
  A[Synthetic generation] --> B[EDA] --> C[Lag/rolling/seasonality features] --> D[Forecast: MA vs Ridge vs Gradient Boosting]
  C --> E[Stockout classifier 14d] --> F[Safety stock / ROP / EOQ] --> G[Streamlit dashboard + reorder CSV]
```
Time-based train/test split (no leakage; features use shifted lags/rolling means). Stock-out rate = stock-out days / all facility-reagent-days. Safety stock = 1.65 x daily SD x sqrt(lead time); reorder point = mean daily use x lead time + safety stock; order quantity = max(EOQ, reorder point - stock). Risk: High if days of stock <= lead time, Medium if <= 2x lead time, else Low. Gradient boosting (scikit-learn HistGradientBoosting) is used as the XGBoost-class model so the repo runs anywhere; XGBoost/LightGBM/Prophet/SHAP are optional drop-ins noted in `requirements.txt`.

## Results
![Consumption](reports/figures/consumption_trend.png)
![Stockout by reagent](reports/figures/stockout_by_reagent.png)
![Feature importance](reports/figures/feature_importance.png)

## Impact and recommendations
Reorder when stock hits the reorder point (not at zero), prioritise High-risk reagents, redistribute near-expiry stock between facilities, and review the dashboard weekly. Earlier warning (14 days, 82% recall) gives procurement time to act before diagnoses are delayed.

## Tech stack
Python, pandas, NumPy, scikit-learn, Matplotlib, Streamlit, Plotly, pytest, GitHub Actions CI.

## Run locally / deploy
```bash
pip install -r requirements.txt
python -m src.data_generation   # regenerate synthetic data
python -m src.train             # train, metrics, figures, reorder list
PYTHONPATH=. pytest -q
streamlit run app/streamlit_app.py
```
Streamlit Community Cloud: repository `kwa-joseph-che/reagent-stockout-prediction`, branch `main`, main file `app/streamlit_app.py`, no secrets required (`.streamlit/config.toml` and `runtime.txt` included).

Data-quality audit of the committed synthetic file: 0 duplicates, 0 missing/negative values, 0 consumption-exceeds-demand; 140 rows have a 1-unit unmet-demand rounding mismatch from the original generator (fixed in `src/data_generation.py` for future regenerations; committed data/metrics unchanged).

## Testing
Automated tests cover data generation, feature engineering, inventory rules and the dashboard analytics module (`src/analysis.py`: KPIs, monthly trends, facility/reagent summaries, risk/expiry, data-quality checks). Streamlit AppTest verified with no exceptions and correct headline metrics. **11 passed** locally.

## Limitations and future work
Synthetic data cannot capture real procurement politics, funding cycles or equipment downtime; EOQ assumes stable ordering/holding costs. Next: connect to DHIS2/facility stock cards, validate on real (governed, anonymised) data, per-reagent Prophet/SARIMA models, SHAP explanations, alerting (email/WhatsApp) and role-based access.

## About me
**Kwa Joseph Che — MPH, BSc Medical Laboratory Sciences.** Medical Laboratory Scientist, Health Project Manager and Health Data Analyst in Bamenda, Cameroon, supervising a 26-facility laboratory network and training 100+ staff. Python · SQL · Power BI · DHIS2. [LinkedIn](https://www.linkedin.com/in/kwa-joseph-che-969a1922b) · [GitHub](https://github.com/kwa-joseph-che)

## License
MIT
