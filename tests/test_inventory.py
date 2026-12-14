from src.inventory_rules import safety_stock,reorder_point,eoq,risk_level,recommend
def test_safety(): assert safety_stock(10,9)>0
def test_rop(): assert reorder_point(10,7,20)==90
def test_eoq(): assert eoq(3650,unit_cost=2)>0
def test_risk(): assert risk_level(5,14)=="High" and risk_level(100,14)=="Low"
def test_recommend(): r=recommend(10,5,2,14,1); assert r["recommended_order_qty"]>=0 and r["risk"]=="High"
