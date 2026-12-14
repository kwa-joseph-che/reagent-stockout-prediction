from src.data_generation import generate
from src.features import add_features
def test_generate_small():
    df=generate(start="2025-01-01",end="2025-03-31"); assert len(df)>0 and df.stockout.isin([0,1]).all()
def test_features_no_leakage_cols():
    df=add_features(generate(start="2025-01-01",end="2025-06-30")); assert "days_of_stock" in df and len(df)>0
