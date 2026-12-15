# Data dictionary (synthetic)

| Column | Description |
|---|---|
| date | Calendar day |
| facility | Synthetic facility (5 facilities) |
| reagent | Reagent / consumable (28 items) |
| tests_performed | Daily demand (tests requested) |
| consumption | Units actually used (capped by stock) |
| unmet_demand | tests_performed - consumption |
| stock_on_hand | End-of-day stock |
| deliveries_received | Units delivered that day |
| supplier_lead_time_days | Simulated supplier lead time |
| expiry_date | Expiry date of current stock batch |
| unit_cost_usd | Synthetic unit cost (USD) |
| expired_units | Units expired / wasted that day |
| stockout | 1 if end-of-day stock is zero |
| stockout_next_14d | Label: stock-out on any of the next 14 days |
| lag_1 / lag_7 / lag_14 | Shifted consumption lags |
| roll_mean_7 / 14 / 30 | Shifted rolling mean consumption |
| days_of_stock | stock_on_hand / 14-day rolling mean consumption |
