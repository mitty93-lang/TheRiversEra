"""Compare shared capacity and initial-stock alternatives across distinct model scenarios."""
import argparse,json
from pathlib import Path
from fractions import Fraction as F
from capacity_grid import solve as grid
from shortfall import f

def solve(d):
    if type(d)is not dict or set(d)!={"battery","capacities_kwh","scenarios"}:raise ValueError("invalid worksheet")
    sc=d["scenarios"];caps=d["capacities_kwh"]
    if type(sc)is not list or not 1<=len(sc)<=16 or type(caps)is not list or not 1<=len(caps)<=64:raise ValueError("bounded scenarios and capacities required")
    by=[];names=set();work=0
    for s in sc:
        if type(s)is not dict or set(s)!={"name","intervals","checkpoints"} or type(s["name"])is not str or not 1<=len(s["name"])<=64 or s["name"] in names:raise ValueError("distinct scenario names required")
        names.add(s["name"]);work+=len(caps)*len(s["intervals"])*len(s["checkpoints"])
        if work>30000:raise ValueError("workload limit")
        r=grid({"worksheet":{"battery":d["battery"],"intervals":s["intervals"]},"checkpoints":s["checkpoints"],"capacities_kwh":caps});by.append((s["name"],r["alternatives"]))
    out=[]
    for group in zip(*(r for _,r in by)):
        capacity=group[0]["capacity_kwh"];bounds=[];impossible=[]
        for (name,_),r in zip(by,group):
            if r["robust_initial_interval"] is None:impossible.append(name)
            else:bounds.append((name,*map(F,r["robust_initial_interval"])))
        lo=max((x[1] for x in bounds),default=F(0));hi=min((x[2] for x in bounds),default=F(capacity))
        common=not impossible and lo<=hi
        out.append({"capacity_kwh":capacity,"common_initial_interval":[str(lo),str(hi)] if common else None,"scenario_feasible_count":len(bounds),"individually_infeasible":impossible,"mutually_conflicting":not impossible and lo>hi,"lower_scenarios":[x[0] for x in bounds if x[1]==lo],"upper_scenarios":[x[0] for x in bounds if x[2]==hi],"scenario_intervals":[{"name":n,"interval":r["robust_initial_interval"]} for (n,_),r in zip(by,group)]})
    good=[x for x in out if x["common_initial_interval"] is not None]
    return {"schema":"homegrid.multi-scenario-capacity.v1","minimum_common_sampled_capacity":good[0]["capacity_kwh"] if good else None,"alternatives":out,"scope":"fictional independent scenario worksheets; shared starting model stock and sampled capacities only"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(2000001)
        if len(b)>2000000:raise ValueError("oversize")
        print(json.dumps(solve(json.loads(b)),indent=2,sort_keys=True))
    except (ValueError,OSError,TypeError,KeyError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
