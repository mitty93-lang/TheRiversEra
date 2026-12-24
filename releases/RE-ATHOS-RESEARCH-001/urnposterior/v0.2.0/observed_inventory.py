"""Exact source and remaining inventory posterior after an observed first target."""
from fractions import Fraction as F
from itertools import product
from collections import defaultdict
from math import prod
from pathlib import Path
import argparse,json
from conditional_arrival import solve as waiting,C
from urnposterior import unique

def solve(d):
    v=waiting(d)
    if v["status"]!="ready":return v
    i,g=d["first_draw"],d["first_target"]
    e,ts=d["evidence"],d["target_groups"]
    k=e["draws"];gs=e["groups"];colors={c for u in e["urns"] for c in u["contents"]}
    sets=[set(x["colors"]) for x in gs];sets.append(colors-set().union(*sets))
    mass=F(0);hist=defaultdict(F);work=0
    for u in e["urns"]:
        n=sum(u["contents"].values())
        if n<k+i:continue
        sizes=[sum(u["contents"].get(c,0) for c in s) for s in sets]
        ranges=[range(a["min"],min(a["max"],z)+1) for a,z in zip(gs,sizes)]
        work+=prod(map(len,ranges))
        if work>2_000_000:raise ValueError("workload limit")
        for sel in product(*ranges):
            rem=k-sum(sel)
            if not 0<=rem<=sizes[-1]:continue
            counts=(*sel,rem);r=n-k;x=sizes[ts[g]]-counts[ts[g]];y=sizes[ts[1-g]]-counts[ts[1-g]]
            if x==0 or C(r-x-y,i-1)==0:continue
            w=F(u["prior"])*F(prod(C(z,j) for z,j in zip(sizes,counts)),C(n,k))
            observed=w*F(C(r-x-y,i-1),C(r,i-1))*F(x,r-i+1)
            mass+=observed
            hist[(u["id"],x-1,y,r-i-x+1-y)]+=observed
    if not mass:raise ArithmeticError("posterior lost mass")
    posterior=defaultdict(F);nextp=defaultdict(F);expect=[F(0)]*3
    for (uid,x,y,o),w in hist.items():
        q=w/mass;posterior[uid]+=q
        for j,z in enumerate((x,y,o)):expect[j]+=q*z
        total=x+y+o
        if total:
            for name,z in zip(("first_target","other_target","neither"),(x,y,o)):nextp[name]+=q*F(z,total)
        else:nextp["exhausted"]+=q
    if sum(nextp.values())!=1 or sum(posterior.values())!=1:raise ArithmeticError("posterior normalization")
    # One-step look-ahead must agree with the previously verified conditional waiting law.
    if d["remaining_horizon"]>=1 and nextp["other_target"]!=F(v["second_arrival_by_wait"][0]):raise ArithmeticError("lookahead mismatch")
    return {"status":"ready","observed_event_probability_given_prior":str(mass),
            "source_posterior":{k:str(x) for k,x in sorted(posterior.items())},
            "joint_inventory":[{"urn":uid,"remaining_first":x,"remaining_other":y,"remaining_neither":o,"probability":str(w/mass)} for (uid,x,y,o),w in sorted(hist.items()) if w],
            "expected_remaining":dict(zip(("first_target","other_target","neither"),map(str,expect))),
            "next_draw":{k:str(nextp[k]) for k in ("first_target","other_target","neither","exhausted")}}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(100001)
        if len(b)>100000:raise ValueError("oversize")
        r=solve(json.loads(b,object_pairs_hook=unique))
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
    print(json.dumps(r,sort_keys=True,indent=2));return int(r["status"]=="hold")
if __name__=="__main__":raise SystemExit(main())
