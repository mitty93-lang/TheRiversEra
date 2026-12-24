"""Piecewise exact unserved-energy curve across assumed starting storage."""
from fractions import Fraction as F
from pathlib import Path
import argparse,json
from reserve_boundary import f
from uncertainty import solve as validate

def curve(doc,worst):
    b={k:f(v) for k,v in doc["battery"].items()};c,r=b["capacity"],b["reserve"]
    pts=[(r,r,F(0))] if c==r else [(r,r,F(0)),(c,c,F(0))]
    def interpol(a,z,t):
        x,s,u=a;xx,ss,uu=z;return (t,s+(ss-s)*(t-x)/(xx-x),u+(uu-u)*(t-x)/(xx-x))
    for row in doc["intervals"]:
        h=f(row["hours"]);net=f(row["generation_min_kwh" if worst else "generation_max_kwh"])-f(row["demand_max_kwh" if worst else "demand_min_kwh"])
        if net>=0:
            charge=min(net,b["charge_kw"]*h)*b["charge_eff"];threshold=c-charge
            def mappt(p):
                x,s,u=p;return x,min(c,s+charge),u
        else:
            demand=-net;deliver=min(demand,b["discharge_kw"]*h);eff=b["discharge_eff"];threshold=r+deliver/eff
            def mappt(p):
                x,s,u=p;served=min(deliver,(s-r)*eff);return x,s-served/eff,u+demand-served
        new=[pts[0]]
        for a,z in zip(pts,pts[1:]):
            if a[1]<threshold<z[1]:
                x=a[0]+(z[0]-a[0])*(threshold-a[1])/(z[1]-a[1])
                new.append(interpol(a,z,x))
            new.append(z)
        pts=[mappt(p) for p in new]
        if len(pts)>5000:raise ValueError("piecewise workload limit")
        # Remove redundant exactly collinear points in the joint state/shortfall curve.
        reduced=[]
        for z in pts:
            reduced.append(z)
            if len(reduced)>=3:
                a,m,v=reduced[-3:];w=m[0]-a[0];q=v[0]-m[0]
                if (m[1]-a[1])*q==(v[1]-m[1])*w and (m[2]-a[2])*q==(v[2]-m[2])*w:reduced.pop(-2)
        pts=reduced
    if any(a[2]<z[2] or a[1]>z[1] for a,z in zip(pts,pts[1:])):raise ArithmeticError("monotonicity")
    return pts
def solve(doc):
    if type(doc)is not dict or set(doc)!={"worksheet","unserved_budget_kwh"}:raise ValueError("worksheet and budget required")
    w=doc["worksheet"];validate(w);budget=f(doc["unserved_budget_kwh"])
    if budget<0 or budget>10**12:raise ValueError("invalid budget")
    if len(w["intervals"])>2000:raise ValueError("interval limit")
    def report(worst):
        points=curve(w,worst);boundary=None
        if points[0][2]<=budget:boundary=points[0][0]
        else:
            for a,z in zip(points,points[1:]):
                if a[2]>budget>=z[2]:
                    boundary=a[0]+(z[0]-a[0])*(a[2]-budget)/(a[2]-z[2]);break
        return {"status":"feasible" if boundary is not None else "infeasible","minimum_initial_kwh":str(boundary) if boundary is not None else None,
                "breakpoints":[{"initial_kwh":str(x),"final_kwh":str(s),"unserved_kwh":str(u)} for x,s,u in points]}
    return {"schema":"homegrid.shortfall-curve.v1","budget_kwh":str(budget),"every_range_trajectory":report(True),"best_range_trajectory":report(False),"scope":"ideal fictional interval energy accounting; no equipment or control"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as s:b=s.read(2000001)
        if len(b)>2000000:raise ValueError("oversize")
        print(json.dumps(solve(json.loads(b)),indent=2,sort_keys=True,allow_nan=False))
    except (ValueError,TypeError,KeyError,ArithmeticError,RecursionError,OSError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
