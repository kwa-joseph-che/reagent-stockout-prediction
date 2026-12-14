"""Inventory optimisation: safety stock, reorder point, EOQ, risk."""
import numpy as np
def safety_stock(daily_std,lead_days,z=1.65): return float(z*daily_std*np.sqrt(max(lead_days,1)))
def reorder_point(avg_daily,lead_days,safety): return float(avg_daily*lead_days+safety)
def eoq(annual_demand,order_cost=50,holding_rate=0.25,unit_cost=1):
    return float(np.sqrt(2*annual_demand*order_cost/max(holding_rate*unit_cost,1e-9)))
def risk_level(days_of_stock,lead_days):
    return "High" if days_of_stock<=lead_days else ("Medium" if days_of_stock<=lead_days*2 else "Low")
def recommend(stock,avg_daily,daily_std,lead_days,unit_cost=1):
    ss=safety_stock(daily_std,lead_days); rop=reorder_point(avg_daily,lead_days,ss)
    qty=max(0,int(np.ceil(max(eoq(avg_daily*365,unit_cost=unit_cost),rop-stock))))
    dos=stock/max(avg_daily,0.01)
    return dict(safety_stock=round(ss,1),reorder_point=round(rop,1),recommended_order_qty=qty,days_of_stock=round(dos,1),risk=risk_level(dos,lead_days))
