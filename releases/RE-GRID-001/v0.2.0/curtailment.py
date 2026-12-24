"""Exact passive modeled curtailment and robust joint shortfall/spill boundary."""
from fractions import Fraction as F
from pathlib import Path
import argparse,json
from shortfall import curve,f,validate
from checkpoints import minimum
def spill_curve(w,high):
    b={k:f(v) for k,v in w["battery"].items()};c,r=b["capacity"],b["reserve"]
    pts=[(r,r,F(0))] if r==c else [(r,r,F(0)),(c,c,F(0))]
    for row in w["intervals"]:
        h=f(row["hours"]);net=f(row["generation_max_kwh" if high else "generation_min_kwh"])-f(row["demand_min_kwh" if high else "demand_max_kwh"])
        if net>=0:
            cap=min(net,b["charge_kw"]*h);eff=b["charge_eff"];threshold=c-cap*eff
            def advance(p):
                x,s,z=p;accepted=min(cap,(c-s)/eff);return x,s+accepted*eff,z+net-accepted
        else:
            eff=b["discharge_eff"];cap=min(-net,b["discharge_kw"]*h);threshold=r+cap/eff
            def advance(p):
                x,s,z=p;return x,max(r,s-cap/eff),z
        new=[pts[0]]
        for a,z in zip(pts,pts[1:]):
            if a[1]<threshold<z[1]:
                x=a[0]+(z[0]-a[0])*(threshold-a[1])/(z[1]-a[1])
                new.append((x,threshold,a[2]+(z[2]-a[2])*(x-a[0])/(z[0]-a[0])))
            new.append(z)
        pts=[advance(p) for p in new]
        if len(pts)>5000:raise ValueError("piecewise workload limit")
        reduced=[]
        for z in pts:
            reduced.append(z)
            if len(reduced)>=3:
                a,m,v=reduced[-3:];w1=m[0]-a[0];w2=v[0]-m[0]
                if all((m[j]-a[j])*w2==(v[j]-m[j])*w1 for j in (1,2)):reduced.pop(-2)
        pts=reduced
    if any(a[2]>z[2] or a[1]>z[1] for a,z in zip(pts,pts[1:])):raise ArithmeticError("nonmonotone spill curve")
    return pts
def maximum(points,budget):
    if points[0][2]>budget:return None
    if points[-1][2]<=budget:return points[-1][0]
    for a,z in zip(points,points[1:]):
        if a[2]<=budget<z[2]:return a[0]+(z[0]-a[0])*(budget-a[2])/(z[2]-a[2])
    raise ArithmeticError("missing crossing")
def solve(d):
    if type(d)is not dict or set(d)!={"worksheet","unserved_budget_kwh","curtailed_budget_kwh"}:raise ValueError("worksheet and two budgets required")
    w=d["worksheet"];validate(w)
    if len(w["intervals"])>2000:raise ValueError("interval limit")
    u,z=f(d["unserved_budget_kwh"]),f(d["curtailed_budget_kwh"])
    if min(u,z)<0 or max(u,z)>10**12:raise ValueError("invalid budgets")
    lo=minimum(curve(w,True),2,u,False);hi=maximum(spill_curve(w,True),z)
    ok=lo is not None and hi is not None and lo<=hi
    def report(p):return [{"initial_kwh":str(x),"final_kwh":str(s),"curtailed_kwh":str(q)} for x,s,q in p]
    return {"schema":"homegrid.robust-curtailment.v1","status":"feasible" if ok else "infeasible","minimum_initial_for_worst_unserved":None if lo is None else str(lo),"maximum_initial_for_worst_curtailment":None if hi is None else str(hi),"all_trajectory_initial_interval":[str(lo),str(hi)] if ok else None,"curtailment_high_corner":report(spill_curve(w,True)),"curtailment_low_corner":report(spill_curve(w,False)),"scope":"fictional ideal passive interval accounting; no equipment or control"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(2000001)
        if len(b)>2000000:raise ValueError("oversize")
        print(json.dumps(solve(json.loads(b)),sort_keys=True,indent=2))
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
