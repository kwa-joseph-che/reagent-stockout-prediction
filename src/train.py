"""Train forecast + stockout models, time-based split, save metrics/figures."""
import json, pickle, pathlib
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sklearn.ensemble import HistGradientBoostingRegressor, HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, precision_score, recall_score, f1_score, roc_auc_score
from src.data_generation import generate
from src.features import add_features, FEATURES
from src.inventory_rules import recommend
def mape(y,p): return float(np.mean(np.abs((y-p)/np.maximum(y,1)))*100)
def main():
    pathlib.Path("data/raw").mkdir(parents=True,exist_ok=True)
    raw=generate(); raw.to_csv("data/raw/synthetic_inventory.csv",index=False)
    df=add_features(raw); df.to_csv("data/processed/features.csv",index=False)
    cut=df["date"].quantile(0.8); tr,te=df[df.date<=cut],df[df.date>cut]
    # forecasting daily consumption
    models={"Moving average (7d)":None,"Ridge regression":Ridge(),"Gradient boosting (HistGB)":HistGradientBoostingRegressor(random_state=42)}
    fmet={}
    for name,m in models.items():
        p=te["roll_mean_7"] if m is None else m.fit(tr[FEATURES],tr["consumption"]).predict(te[FEATURES])
        p=np.maximum(p,0); fmet[name]=dict(MAE=round(mean_absolute_error(te.consumption,p),3),RMSE=round(mean_squared_error(te.consumption,p)**.5,3),MAPE_pct=round(mape(te.consumption.values,p),2))
    best=models["Gradient boosting (HistGB)"]
    # classification
    clf=HistGradientBoostingClassifier(random_state=42).fit(tr[FEATURES],tr.stockout_next_14d)
    prob=clf.predict_proba(te[FEATURES])[:,1]; pred=(prob>=0.5).astype(int)
    cmet=dict(precision=round(precision_score(te.stockout_next_14d,pred,zero_division=0),3),recall=round(recall_score(te.stockout_next_14d,pred,zero_division=0),3),F1=round(f1_score(te.stockout_next_14d,pred,zero_division=0),3),ROC_AUC=round(roc_auc_score(te.stockout_next_14d,prob),3),positive_rate_test=round(float(te.stockout_next_14d.mean()),3))
    # permutation importance (fast, sample)
    from sklearn.inspection import permutation_importance
    imp=permutation_importance(clf,te[FEATURES].sample(min(5000,len(te)),random_state=42),te.stockout_next_14d.sample(min(5000,len(te)),random_state=42),n_repeats=3,random_state=42)
    importance=sorted(zip(FEATURES,imp.importances_mean),key=lambda x:-x[1])
    metrics=dict(rows=int(len(raw)),facilities=5,reagents=28,date_range=[str(raw.date.min().date()),str(raw.date.max().date())],stockout_rate_pct=round(float(raw.stockout.mean()*100),2),expired_units=int(raw.expired_units.sum()),forecasting=fmet,classification=cmet,top_features=[(k,round(float(v),4)) for k,v in importance[:8]])
    pathlib.Path("reports/metrics.json").write_text(json.dumps(metrics,indent=2))
    with open("models/stockout_model.pkl","wb") as f: pickle.dump(clf,f)
    with open("models/forecast_model.pkl","wb") as f: pickle.dump(best,f)
    # figures
    raw.groupby("date").consumption.sum().rolling(14).mean().plot(figsize=(10,4),title="Daily consumption (14-day mean, synthetic)"); plt.tight_layout(); plt.savefig("reports/figures/consumption_trend.png",dpi=150); plt.close()
    raw.groupby("reagent").stockout.mean().sort_values().tail(12).plot.barh(figsize=(9,5),title="Stockout rate by reagent (top 12)"); plt.tight_layout(); plt.savefig("reports/figures/stockout_by_reagent.png",dpi=150); plt.close()
    pd.Series(dict(importance[:10])).plot.barh(figsize=(9,5),title="Permutation importance - stockout model"); plt.tight_layout(); plt.savefig("reports/figures/feature_importance.png",dpi=150); plt.close()
    # reorder list latest
    latest=df.sort_values("date").groupby(["facility","reagent"]).tail(1).copy()
    recs=[recommend(r.stock_on_hand,r.roll_mean_14,r.roll_std_14 or 1,r.supplier_lead_time_days,r.unit_cost_usd) for r in latest.itertuples()]
    out=pd.concat([latest[["facility","reagent","stock_on_hand","unit_cost_usd","days_to_expiry"]].reset_index(drop=True),pd.DataFrame(recs)],axis=1)
    out["expiry_alert"]=np.where((out.days_to_expiry<60)&(out.days_of_stock>out.days_to_expiry),"Expiring before use","")
    out.sort_values("days_of_stock").to_csv("reports/reorder_recommendations.csv",index=False)
    print(json.dumps(metrics,indent=2))
if __name__=="__main__": main()
