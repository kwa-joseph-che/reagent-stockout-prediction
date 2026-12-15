"""Generate realistic SYNTHETIC laboratory inventory data (seed fixed)."""
import numpy as np, pandas as pd
REAGENTS=[("Malaria RDT",45,0.60,180),("HIV test kit",28,1.20,365),("CBC reagent pack",12,18,180),("Glucose strips",60,0.25,365),("Urinalysis strips",50,0.18,365),("Gram stain kit",8,6,365),("Blood grouping antisera",15,4,180),("Culture media plates",35,0.90,90),("Syphilis RDT",18,0.55,365),("Hepatitis B RDT",16,0.70,365),("Pregnancy test",22,0.40,365),("Widal reagent",10,3,180),("Sickle cell test",9,2.5,180),("CD4 reagent",6,25,90),("Viral load reagent",5,30,90),("GeneXpert cartridge",14,9.98,365),("AFB stain kit",7,5,365),("Cholesterol reagent",11,2.2,180),("Creatinine reagent",13,1.8,180),("ALT reagent",12,1.6,180),("Bilirubin reagent",10,1.7,180),("Electrolyte reagent",9,3.5,180),("Coagulation reagent",8,4.5,180),("Blood culture bottle",20,3,365),("Stool test kit",17,0.8,365),("Dengue RDT",7,1.5,365),("Typhoid RDT",15,0.65,365),("Latex gloves (box)",30,4,730)]
FACILITIES=[("Facility A - Urban Hospital",1.4),("Facility B - District Hospital",1.1),("Facility C - Health Centre",0.7),("Facility D - Rural Hospital",0.9),("Facility E - Health Centre",0.55)]
def generate(seed=42,start="2024-01-01",end="2025-12-31"):
    rng=np.random.default_rng(seed); dates=pd.date_range(start,end,freq="D"); rows=[]
    for fac,fscale in FACILITIES:
        for name,base,cost,shelf in REAGENTS:
            stock=base*fscale*rng.uniform(20,45); pending=[]; expiry=dates[0]+pd.Timedelta(days=int(shelf*rng.uniform(.5,1)))
            for d in dates:
                delivered=sum(q for a,q in pending if a==d); pending=[p for p in pending if p[0]!=d]; stock+=delivered
                if delivered: expiry=d+pd.Timedelta(days=shelf)
                season=1+ (0.55*np.sin((d.dayofyear-120)/365*2*np.pi) if "Malaria" in name else 0.15*np.sin((d.dayofyear-60)/365*2*np.pi))
                dow=0.65 if d.weekday()>=5 else 1.0; spike=1.8 if rng.random()<0.004 else 1.0
                demand=rng.poisson(max(0.1,base*fscale*season*dow*spike)); used=int(min(stock,demand)); stock-=used
                expired=int(rng.poisson(max(stock,0)*0.0002)); stock=max(0,stock-expired)
                if d>=expiry and stock>0: expired=int(stock*rng.uniform(.1,.4)); stock-=expired; expiry=d+pd.Timedelta(days=shelf)
                lead=int(np.clip(rng.normal(14,5),3,45))
                if stock < base*fscale*12 and not pending and rng.random()<0.25:
                    pending.append((d+pd.Timedelta(days=lead), int(base*fscale*rng.uniform(25,45))))
                rows.append(dict(date=d,facility=fac,reagent=name,tests_performed=int(demand),consumption=int(used),unmet_demand=int(demand-used),stock_on_hand=int(stock),deliveries_received=int(delivered),supplier_lead_time_days=lead,expiry_date=expiry,unit_cost_usd=cost,expired_units=int(expired),stockout=int(stock==0)))
    return pd.DataFrame(rows)
if __name__=="__main__":
    df=generate(); df.to_csv("data/raw/synthetic_inventory.csv",index=False); print(df.shape)
