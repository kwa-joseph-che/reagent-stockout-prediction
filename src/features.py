"""Feature engineering with lags/rolling means (no leakage: shifted)."""
import pandas as pd, numpy as np
def add_features(df):
    df=df.sort_values(["facility","reagent","date"]).copy(); g=df.groupby(["facility","reagent"])
    for lag in [1,7,14]: df[f"lag_{lag}"]=g["consumption"].shift(lag)
    for w in [7,14,30]: df[f"roll_mean_{w}"]=g["consumption"].transform(lambda s:s.shift(1).rolling(w).mean())
    df["roll_std_14"]=g["consumption"].transform(lambda s:s.shift(1).rolling(14).std())
    df["days_of_stock"]=df["stock_on_hand"]/(df["roll_mean_14"]+0.01)
    df["dow"]=df["date"].dt.dayofweek; df["month"]=df["date"].dt.month
    df["sin_doy"]=np.sin(2*np.pi*df["date"].dt.dayofyear/365); df["cos_doy"]=np.cos(2*np.pi*df["date"].dt.dayofyear/365)
    df["days_to_expiry"]=(df["expiry_date"]-df["date"]).dt.days
    # label: stockout on any of next 14 days
    df["stockout_next_14d"]=g["stockout"].transform(lambda s:s.shift(-14).rolling(14).max())
    return df.dropna().reset_index(drop=True)
FEATURES=["lag_1","lag_7","lag_14","roll_mean_7","roll_mean_14","roll_mean_30","roll_std_14","stock_on_hand","days_of_stock","supplier_lead_time_days","dow","month","sin_doy","cos_doy","days_to_expiry","unit_cost_usd"]
