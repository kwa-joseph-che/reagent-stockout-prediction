# Forecasting Laboratory Reagent Stock-Outs and Prevention Systems

![Python](https://img.shields.io/badge/Python-3.12-blue) ![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-orange) ![Streamlit](https://img.shields.io/badge/Streamlit-dashboard-red) ![License](https://img.shields.io/badge/License-MIT-green)

An end-to-end data science system that forecasts laboratory reagent demand, predicts stockouts within the next 14 days, and recommends when and how much to reorder — built for hospital laboratory networks in low-resource settings. **All data are synthetic** (generated in `src/data_generation.py`, seed 42); no real patient or hospital data are used.

## Problem
Reagent stockouts delay diagnoses (malaria, HIV, TB, blood grouping) and disrupt patient care, while overstocking wastes scarce funds through expiry. Facilities often reorder reactively, with variable supplier lead times and seasonal demand (e.g. malaria peaks in the rainy season).

## Objectives & key results (real, from `reports/metrics.json`)
- 102,340 daily records: 5 facilities × 28 reagents, 2024-01-01 to 2025-12-31. Simulated stockout rate **10.59%** of facility-reagent-days; 5,876 expired units.
- **Demand forecasting** (time-based split, last 20% as test): gradient boosting MAE **2.85**, RMSE **4.17**, MAPE **41.0%** — vs 7-day moving average MAE 4.49 and Ridge MAE 3.86. MAPE is high because many reagents have low daily counts; MAE is the operationally meaningful metric.
- **Stockout classification (next 14 days)**: precision **0.744**, recall **0.819**, F1 **0.780**, ROC-AUC **0.946**.
- Top predictor by permutation importance: **days of stock remaining**, then 30/14-day rolling consumption and seasonality — clinically intuitive and actionable.
- Inventory engine outputs safety stock, reorder point, EOQ-based order quantity, High/Medium/Low risk, and expiry alerts (`reports/reorder_recommendations.csv`).

## Data
Synthetic daily consumption, tests performed, stock on hand, deliveries, supplier lead times (mean ~14 days), expiry dates, unit costs, seasonality, demand spikes, supply delays and stockout events. See `data/data_dictionary.md`.

## Methodology
```mermaid
flowchart LR
  A[Synthetic generation] --> B[EDA] --> C[Lag/rolling/seasonality features] --> D[Forecast: MA vs Ridge vs Gradient Boosting]
  C --> E[Stockout classifier 14d] --> F[Safety stock / ROP / EOQ] --> G[Streamlit dashboard + reorder CSV]
```
Time-based train/test split (no leakage; features use shifted lags/rolling means). Gradient boosting (scikit-learn HistGradientBoosting) is used as the XGBoost-class model so the repo runs anywhere; XGBoost/LightGBM/Prophet/SHAP are optional drop-ins noted in `requirements.txt`.

## Results
![Consumption](reports/figures/consumption_trend.png)
![Stockout by reagent](reports/figures/stockout_by_reagent.png)
![Feature importance](reports/figures/feature_importance.png)

## Impact & recommendations
Reorder when stock hits the reorder point (not at zero), prioritise High-risk reagents, redistribute near-expiry stock between facilities, and review the dashboard weekly. Earlier warning (14 days, 82% recall) gives procurement time to act before diagnoses are delayed.

## Limitations & next steps
Synthetic data cannot capture real procurement politics, funding cycles or equipment downtime. Next: connect to DHIS2/facility stock cards, validate on real (governed, anonymised) data, add Prophet/SARIMA per-reagent models, SHAP explanations, and deployment with alerts.

## How to run
```bash
pip install -r requirements.txt
python -m src.data_generation   # regenerate synthetic data
python -m src.train             # train, metrics, figures, reorder list
streamlit run app/streamlit_app.py
pytest -q
```

## Tech stack
Python, pandas, NumPy, scikit-learn, Matplotlib, Streamlit, Plotly, pytest, GitHub Actions CI.

## About Me

### 👋 Kwa Joseph Che — MPH, BSc MLS

**Medical Laboratory Scientist | Health Project Manager | Health Data Analyst**  
📍 Bamenda, Cameroon

> Turning laboratory and health-facility data into decisions that keep services running and improve care.

With **8 years of experience with CHS**, I supervise a **26-facility laboratory network** and support **100+ staff**. I combine frontline laboratory expertise with data analytics to strengthen quality, prevent reagent stock-outs, and help managers act before small problems become service disruptions.

| At a glance | |
| --- | --- |
| 🎓 **Qualifications** | MPH · BSc in Medical Laboratory Science (MLS) |
| 🧪 **Experience** | 8 years with CHS |
| 🏥 **Network** | 26 facilities · 100+ staff |
| 📊 **Tools** | Python · SQL · Power BI · DHIS2 |
| 🔭 **Focus** | Laboratory systems, forecasting, inventory & stock-out prevention |

**Let's connect:** [LinkedIn](https://www.linkedin.com/in/kwa-joseph-che-969a1922b) · [GitHub](https://github.com/kwa-joseph-che)
