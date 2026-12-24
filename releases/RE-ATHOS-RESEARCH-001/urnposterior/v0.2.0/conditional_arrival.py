"""Posterior waiting-time law given a first target observed on a specified draw."""
from fractions import Fraction as F
from itertools import product
from collections import defaultdict
from math import comb, prod
from pathlib import Path
import argparse,json
from urnposterior import unique
from arrival_pair import solve as validate

def C(n,k):
    return comb(n,k) if 0<=k<=n else 0

def solve(d):
    if type(d) is not dict or set(d)!={"evidence","target_groups","first_target","first_draw","remaining_horizon"}:
        raise ValueError("invalid worksheet")
    i,h,g=d["first_draw"],d["remaining_horizon"],d["first_target"]
    if type(i)is not int or type(h)is not int or type(g)is not int or not 1<=i<=50 or not 0<=h<=50 or g not in (0,1):
        raise ValueError("bounds")
    e,ts=d["evidence"],d["target_groups"]
    v=validate({"evidence":e,"target_groups":ts,"horizon":1})
    if v["status"]!="ready":return {"status":"hold","reason":"initial evidence has zero probability"}
    k=e["draws"];gs=e["groups"]
    colors={c for u in e["urns"] for c in u["contents"]}
    sets=[set(x["colors"]) for x in gs]
    sets.append(colors-set().union(*sets))
    mass=F(0);hist=defaultdict(F);exhausted=remaining=F(0);work=0
    for u in e["urns"]:
        n=sum(u["contents"].values())
        if n<k+i:continue
        sizes=[sum(u["contents"].get(c,0) for c in s) for s in sets]
        ranges=[range(a["min"],min(a["max"],z)+1) for a,z in zip(gs,sizes)]
        work+=prod(map(len,ranges))*max(1,h)
        if work>2_000_000:raise ValueError("workload limit")
        for sel in product(*ranges):
            rem=k-sum(sel)
            if not 0<=rem<=sizes[-1]:continue
            draws=(*sel,rem)
            r=n-k;x=sizes[ts[g]]-draws[ts[g]];y=sizes[ts[1-g]]-draws[ts[1-g]]
            if x==0 or r<i or C(r-x-y,i-1)==0:continue
            w=F(u["prior"])*F(prod(C(z,j) for z,j in zip(sizes,draws)),C(n,k))
            observed=w*F(C(r-x-y,i-1),C(r,i-1))*F(x,r-i+1)
            mass+=observed
            left=r-i;limit=min(left,h);local=F(0)
            for j in range(1,limit+1):
                p=observed*F(C(left-y,j-1),C(left,j-1))*F(y,left-j+1)
                hist[j]+=p;local+=p
            expected=observed*(1-F(C(left-y,limit),C(left,limit)))
            if local!=expected:raise ArithmeticError("survival identity mismatch")
            if left<=h:exhausted+=observed-local
            else:remaining+=observed-local
    if mass==0:return {"status":"hold","reason":"observed first arrival has zero probability"}
    if sum(hist.values())+exhausted+remaining!=mass:raise ArithmeticError("mass mismatch")
    completed=sum(hist.values())
    restricted_mean=(sum(j*p for j,p in hist.items())+h*(mass-completed))/mass
    return {"status":"ready","first_observation_probability_given_evidence":str(mass/F(v["evidence_probability"])),
            "second_arrival_by_wait":[str(hist[j]/mass) for j in range(1,h+1)],
            "completed":str(completed/mass),"exhausted_without_second":str(exhausted/mass),
            "remaining_without_second":str(remaining/mass),
            "mean_wait_given_completion":str(sum(j*p for j,p in hist.items())/completed) if completed else None,
            "mean_wait_capped_at_horizon":str(restricted_mean)}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(100001)
        if len(b)>100000:raise ValueError("oversize")
        r=solve(json.loads(b,object_pairs_hook=unique))
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
    print(json.dumps(r,sort_keys=True,indent=2));return int(r["status"]=="hold")
if __name__=="__main__":raise SystemExit(main())
