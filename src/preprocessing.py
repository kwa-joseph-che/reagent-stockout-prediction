import pandas as pd
def load(path="data/raw/synthetic_inventory.csv"):
    df=pd.read_csv(path,parse_dates=["date","expiry_date"]); return df.sort_values("date")
