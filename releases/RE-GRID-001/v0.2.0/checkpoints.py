"""Exact joint deadline feasibility for assumed passive household energy accounting."""
from fractions import Fraction as F
from pathlib import Path
import argparse,json
from shortfall import curve,f,validate

def minimum(points,col,bound,increasing):
    def good(y):return y>=bound if increasing else y<=bound
    if good(points[0][col]):return points[0][0]
    for a,b in zip(points,points[1:]):
        if good(b[col]):
            if a[col]==b[col]:raise ArithmeticError("invalid transition")
            return a[0]+(b[0]-a[0])*(bound-a[col])/(b[col]-a[col])
    return None

def solve(d):
    if type(d)is not dict or set(d)!={"worksheet","checkpoints"}:raise ValueError("worksheet and checkpoints required")
    w=d["worksheet"];validate(w)
    c=d["checkpoints"];rows=w["intervals"];labels=[r["interval"] for r in rows]
    if type(c)is not list or not 1<=len(c)<=128 or len(rows)>128:raise ValueError("checkpoint or interval limit")
    seen=set();cs=[]
    for q in c:
        if type(q)is not dict or set(q)!={"after","max_cumulative_unserved_kwh","min_stored_kwh"} or q["after"] not in labels or q["after"] in seen:raise ValueError("invalid checkpoint")
        seen.add(q["after"]);u=f(q["max_cumulative_unserved_kwh"]);s=f(q["min_stored_kwh"])
        if min(u,s)<0 or max(u,s)>10**12:raise ValueError("invalid bounds")
        cs.append((labels.index(q["after"])+1,q["after"],u,s))
    cs.sort()
    def report(worst):
        limits=[];reject=[];global_min=f(w["battery"]["reserve"])
        for idx,label,u,s in cs:
            pts=curve({**w,"intervals":rows[:idx]},worst)
            a=minimum(pts,2,u,False);b=minimum(pts,1,s,True)
            for kind,v in (("cumulative_unserved",a),("stored_energy",b)):
                if v is None:reject.append({"after":label,"constraint":kind})
                else:global_min=max(global_min,v)
                limits.append({"after":label,"constraint":kind,"minimum_initial_kwh":None if v is None else str(v)})
        return {"status":"infeasible" if reject else "feasible","minimum_initial_kwh":None if reject else str(global_min),
          "constraint_boundaries":limits,"infeasible_constraints":reject,"binding_constraints":[] if reject else [v for v in limits if v["minimum_initial_kwh"]==str(global_min)]}
    return {"schema":"homegrid.deadline-budget.v1","every_range_trajectory":report(True),"best_range_trajectory":report(False),"scope":"fictional ideal passive interval accounting, not equipment or control"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(2000001)
        if len(b)>2000000:raise ValueError("oversize")
        print(json.dumps(solve(json.loads(b)),sort_keys=True,indent=2))
    except (ValueError,TypeError,KeyError,ArithmeticError,RecursionError,OSError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
