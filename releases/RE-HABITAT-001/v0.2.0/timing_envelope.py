"""Compare bounded fictional habitat outage and resupply timing scenarios."""
import argparse,json,sys
from decimal import Decimal as D,InvalidOperation
from dataclasses import replace
from pathlib import Path
from habitat_water import Config,simulate
def solve(d):
    if type(d)is not dict or set(d)!={"config","outage_length","outage_starts","delivery_volume_L","delivery_days"}:raise ValueError("unexpected worksheet fields")
    c=d["config"];allowed=set(Config.__dataclass_fields__)-{"outages","deliveries"}
    if type(c)is not dict or not set(c)<=allowed:raise ValueError("unsupported configuration")
    vals={k:(v if k in ("days","crew") else D(str(v))) for k,v in c.items()}
    b=Config(**vals);b.validate()
    n=b.days;length=d["outage_length"];starts=d["outage_starts"];deliveries=d["delivery_days"]
    if not 1<=n<=365 or type(length)is not int or not 1<=length<=n:raise ValueError("horizon/outage length limit")
    def days(v,hi):
        if type(v)is not list or not v or len(v)>365 or any(type(x)is not int or not 1<=x<=hi for x in v) or len(set(v))!=len(v):raise ValueError("invalid distinct timing values")
        return sorted(v)
    starts=days(starts,n-length+1);deliveries=days(deliveries,n)
    if len(starts)*len(deliveries)*n>200_000:raise ValueError("scenario horizon workload limit")
    v=D(str(d["delivery_volume_L"]))
    if not v.is_finite() or not 0<=v<=D("1e9"):raise ValueError("invalid volume")
    rows=[]
    for a in starts:
      for day in deliveries:
        r=simulate(replace(b,outages=((a,a+length-1),),deliveries=((day,v),)))["summary"]
        rows.append({"outage_start":a,"outage_end":a+length-1,"delivery_day":day,
          "minimum_L":r["min_potable_L"],"end_supply_L":r["end_potable_L"],"unserved_L":r["unserved_L"],
          "losses_L":r["total_losses_L"],"first_breach":r["first_reserve_breach_day"],"first_shortage":r["first_unserved_day"]})
    def extrema(key):
        lo=min(r[key] for r in rows);hi=max(r[key] for r in rows)
        def witnesses(t):return [{"outage_start":r["outage_start"],"delivery_day":r["delivery_day"]} for r in rows if r[key]==t]
        return {"minimum":lo,"maximum":hi,"min_witnesses":witnesses(lo),"max_witnesses":witnesses(hi)}
    return {"schema":"habitatwater.timing-envelope.v1","scenario_count":len(rows),"all_serve":all(r["unserved_L"]==0 for r in rows),
      "reserve_breach_scenarios":sum(r["first_breach"] is not None for r in rows),
      "shortage_scenarios":sum(r["first_shortage"] is not None for r in rows),
      "extrema":{k:extrema(k) for k in ("minimum_L","end_supply_L","unserved_L","losses_L")},"scenarios":rows,
      "scope":"fictional two-tank daily mass accounting, no water safety or treatment claims"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
      with a.worksheet.open("rb") as f:raw=f.read(100001)
      if len(raw)>100000:raise ValueError("oversize")
      print(json.dumps(solve(json.loads(raw)),sort_keys=True,indent=2,default=lambda x:format(x,"f")));return 0
    except (OSError,ValueError,KeyError,TypeError,InvalidOperation,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":raise SystemExit(main())
