"""Exact robust joint multi-deadline shortfall, reserve and curtailment envelope."""
import argparse,json
from pathlib import Path
from shortfall import curve,f,validate
from checkpoints import minimum
from curtailment import spill_curve,maximum

def solve(d):
    if type(d)is not dict or set(d)!={"worksheet","checkpoints"}:raise ValueError("worksheet and checkpoints required")
    w=d["worksheet"];validate(w)
    rows=w["intervals"];labels=[x["interval"] for x in rows];cs=d["checkpoints"]
    if type(cs)is not list or not 1<=len(cs)<=128 or len(rows)>128:raise ValueError("checkpoint limit")
    seen=set();constraints=[]
    for q in cs:
        if type(q)is not dict or set(q)!={"after","max_cumulative_unserved_kwh","min_stored_kwh","max_cumulative_curtailed_kwh"} or q["after"] not in labels or q["after"] in seen:raise ValueError("invalid checkpoint")
        seen.add(q["after"]);u,s,z=map(f,(q["max_cumulative_unserved_kwh"],q["min_stored_kwh"],q["max_cumulative_curtailed_kwh"]))
        if min(u,s,z)<0 or max(u,s,z)>10**12:raise ValueError("invalid budgets")
        constraints.append((labels.index(q["after"])+1,q["after"],u,s,z))
    lo=f(w["battery"]["reserve"]);hi=f(w["battery"]["capacity"]);out=[];bad=[]
    for idx,label,u,s,z in sorted(constraints):
        prefix={**w,"intervals":rows[:idx]}
        low=curve(prefix,True);high=spill_curve(prefix,True)
        a=minimum(low,2,u,False);b=minimum(low,1,s,True);c=maximum(high,z)
        for kind,bound,direction in (("unserved",a,"minimum"),("stored",b,"minimum"),("curtailed",c,"maximum")):
            r={"after":label,"constraint":kind,"direction":direction,"initial_kwh":None if bound is None else str(bound)}
            out.append(r)
            if bound is None:bad.append(r)
            elif direction=="minimum":lo=max(lo,bound)
            else:hi=min(hi,bound)
    feasible=not bad and lo<=hi
    return {"schema":"homegrid.joint-deadline-budgets.v1","status":"feasible" if feasible else "infeasible","robust_initial_interval":[str(lo),str(hi)] if feasible else None,
            "lower_kwh":str(lo),"upper_kwh":str(hi),"constraint_boundaries":out,"individually_impossible":bad,
            "binding_lower":[x for x in out if x["direction"]=="minimum" and x["initial_kwh"]==str(lo)],
            "binding_upper":[x for x in out if x["direction"]=="maximum" and x["initial_kwh"]==str(hi)],
            "scope":"fictional ideal passive interval accounting; no equipment or control"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(2000001)
        if len(b)>2000000:raise ValueError("oversize")
        print(json.dumps(solve(json.loads(b)),sort_keys=True,indent=2));return 0
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":raise SystemExit(main())
