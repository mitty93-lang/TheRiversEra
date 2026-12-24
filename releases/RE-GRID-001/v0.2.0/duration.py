"""Exact shortage-duration and interval-count bounds for passive meter scenarios."""
from fractions import Fraction as F
from pathlib import Path
import argparse,json
from shortfall import curve,f,validate
from checkpoints import minimum
def solve(d):
    if type(d)is not dict or set(d)!={"worksheet","interval_shortfall_threshold_kwh","maximum_shortfall_intervals","maximum_shortfall_hours"}:raise ValueError("invalid worksheet")
    w=d["worksheet"];validate(w);rows=w["intervals"];b={k:f(v) for k,v in w["battery"].items()}
    if len(rows)>128:raise ValueError("interval limit")
    threshold=f(d["interval_shortfall_threshold_kwh"]);hours=f(d["maximum_shortfall_hours"]);count=d["maximum_shortfall_intervals"]
    if threshold<0 or hours<0 or threshold>10**12 or hours>10**12 or type(count)is not int or not 0<=count<=len(rows):raise ValueError("invalid shortage limits")
    def report(worst):
        limits=[]
        for i,row in enumerate(rows):
            h=f(row["hours"]);gap=f(row["demand_max_kwh" if worst else "demand_min_kwh"])-f(row["generation_min_kwh" if worst else "generation_max_kwh"])
            needed=max(F(0),gap-threshold)
            if needed==0:x=b["reserve"]
            elif needed>b["discharge_kw"]*h:x=None
            else:
                pre=curve({**w,"intervals":rows[:i]},worst)
                x=minimum(pre,1,b["reserve"]+needed/b["discharge_eff"],True)
            limits.append((row["interval"],h,x))
        points=sorted({b["reserve"],b["capacity"]}|{x for _,_,x in limits if x is not None})
        records=[];boundary=None
        for z in points:
            unmet=[(label,h) for label,h,x in limits if x is None or z<x];u=sum((h for _,h in unmet),F(0))
            records.append({"initial_kwh":str(z),"shortfall_intervals":len(unmet),"shortfall_hours":str(u)})
            if boundary is None and len(unmet)<=count and u<=hours:boundary=z
        return {"status":"feasible" if boundary is not None else "infeasible","minimum_initial_kwh":None if boundary is None else str(boundary),"irreducible_shortfall_intervals":sum(x is None for _,_,x in limits),
          "irreducible_shortfall_hours":str(sum((h for _,h,x in limits if x is None),F(0))),"threshold_boundaries":[{"interval":n,"hours":str(h),"minimum_initial_kwh":str(x) if x is not None else None} for n,h,x in limits],"step_curve":records}
    return {"schema":"homegrid.shortfall-duration.v1","interval_shortfall_threshold_kwh":str(threshold),"maximum_shortfall_intervals":count,"maximum_shortfall_hours":str(hours),"every_range_trajectory":report(True),"best_range_trajectory":report(False),"scope":"ideal fictional interval accounting, whole interval duration counted if modeled shortfall exceeds threshold"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(2000001)
        if len(b)>2000000:raise ValueError("oversize")
        print(json.dumps(solve(json.loads(b)),sort_keys=True,indent=2))
    except (ValueError,TypeError,KeyError,ArithmeticError,RecursionError,OSError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
