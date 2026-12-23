"""Exact decimal scenario-level integer delivery threshold in a fictional two-tank model."""
import argparse,json,sys
from pathlib import Path
from decimal import Decimal as D,InvalidOperation
from dataclasses import replace
from habitat_water import Config,simulate

def solve(d):
    if type(d)is not dict or set(d)!={"config","outage_length","outage_starts","delivery_days","maximum_units","unit_L","minimum_stock_L","max_unserved_L"}:raise ValueError("unexpected worksheet fields")
    c=d["config"];allowed=set(Config.__dataclass_fields__)-{"outages","deliveries"}
    if type(c)is not dict or not set(c)<=allowed:raise ValueError("invalid config")
    b=Config(**{k:(v if k in ("days","crew") else D(str(v))) for k,v in c.items()});b.validate()
    h,l,s,t,m=b.days,d["outage_length"],d["outage_starts"],d["delivery_days"],d["maximum_units"]
    if type(l)is not int or not 1<=l<=h<=365 or type(m)is not int or not 0<=m<=1_000_000:raise ValueError("workload or horizon bounds")
    def days(x,hi):
        if type(x)is not list or not x or any(type(i)is not int or not 1<=i<=hi for i in x) or len(x)!=len(set(x)):raise ValueError("distinct valid days required")
        return sorted(x)
    s=days(s,h-l+1);t=days(t,h)
    step,stock,budget=map(lambda x:D(str(x)),(d["unit_L"],d["minimum_stock_L"],d["max_unserved_L"]))
    if any(not x.is_finite() for x in (step,stock,budget)) or not 0<step<=D("1e9") or not 0<=stock<=D("1e9") or not 0<=budget<=D("1e9") or step*m>D("1e9"):raise ValueError("invalid thresholds")
    if h*len(s)*len(t)*(m.bit_length()+4)>2_000_000:raise ValueError("workload limit")
    rows=[]
    for start in s:
      for day in t:
        def run(k):
            r=simulate(replace(b,outages=((start,start+l-1),),deliveries=((day,D(k)*step),)))["summary"]
            return r["min_potable_L"]>=stock and r["unserved_L"]<=budget,r["min_potable_L"],r["unserved_L"]
        x=run(m)
        if not x[0]:
            rows.append({"outage_start":start,"delivery_day":day,"minimum_units":None,"at_cap":{"min_stock_L":x[1],"unserved_L":x[2]}});continue
        lo,hi=0,m
        while lo<hi:
            mid=(lo+hi)//2
            if run(mid)[0]:hi=mid
            else:lo=mid+1
        a=run(lo);q=run(lo-1) if lo else None
        if not a[0] or q is not None and q[0]:raise ArithmeticError("threshold witness failure")
        rows.append({"outage_start":start,"delivery_day":day,"minimum_units":lo,"at_boundary":{"min_stock_L":a[1],"unserved_L":a[2]},"one_unit_less":None if q is None else {"min_stock_L":q[1],"unserved_L":q[2]}})
    possible=all(x["minimum_units"] is not None for x in rows)
    robust=max(x["minimum_units"] for x in rows) if possible else None
    return {"schema":"habitatwater.delivery-boundary.v1","status":"feasible" if possible else "infeasible","scenario_count":len(rows),
      "robust_minimum_units":robust,"robust_model_volume_L":None if robust is None else robust*step,
      "binding_scenarios":[{"outage_start":r["outage_start"],"delivery_day":r["delivery_day"]} for r in rows if possible and r["minimum_units"]==robust],
      "impossible_scenarios":sum(x["minimum_units"] is None for x in rows),"units_L":step,"scenarios":rows,
      "scope":"fictional two-tank mass accounting and modeled discrete threshold; no physical reserve or water safety claim"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
      with a.worksheet.open("rb") as f:b=f.read(100001)
      if len(b)>100000:raise ValueError("oversize")
      print(json.dumps(solve(json.loads(b)),sort_keys=True,indent=2,default=lambda x:format(x,"f")));return 0
    except (OSError,ValueError,KeyError,TypeError,InvalidOperation,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":raise SystemExit(main())
