import pickle, pandas as pd
from src.features import FEATURES
def predict_stockout(df,path="models/stockout_model.pkl"):
    with open(path,"rb") as f: m=pickle.load(f)
    return m.predict_proba(df[FEATURES])[:,1]
