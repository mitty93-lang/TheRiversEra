"""Condition exact finite urn inventory on an interval-observed future block."""
from fractions import Fraction as F
from collections import defaultdict
from math import comb
from pathlib import Path
import argparse,json
from observed_inventory import solve as prior
from block_predictive import solve as predictive
from urnposterior import unique
NAMES=("first_target","other_target","neither","unfilled")

def solve(doc):
    if type(doc)is not dict or set(doc)!={"observation","block_draws","bounds"}:raise ValueError("observation, block_draws, bounds required")
    h=doc["block_draws"];bounds=doc["bounds"]
    if type(h)is not int or not 0<=h<=1000 or type(bounds)is not dict or set(bounds)!=set(NAMES):raise ValueError("invalid bounds")
    for v in bounds.values():
        if type(v)is not list or len(v)!=2 or any(type(x)is not int for x in v) or not 0<=v[0]<=v[1]<=h:raise ValueError("invalid interval")
    def matches(c):return all(bounds[n][0]<=v<=bounds[n][1] for n,v in zip(NAMES,c))
    p=prior(doc["observation"])
    if p["status"]!="ready":return p
    mass=F(0);post=defaultdict(F);work=0
    for row in p["joint_inventory"]:
        x,y,z=(row["remaining_"+q] for q in ("first","other","neither"));n=x+y+z;k=min(h,n)
        if not bounds["unfilled"][0]<=h-k<=bounds["unfilled"][1]:continue
        den=comb(n,k);w=F(row["probability"])
        for a in range(max(0,k-y-z,bounds["first_target"][0]),min(k,x,bounds["first_target"][1])+1):
            for b in range(max(0,k-a-z,bounds["other_target"][0]),min(k-a,y,bounds["other_target"][1])+1):
                work+=1
                if work>2_000_000:raise ValueError("workload limit")
                c=k-a-b
                if not matches((a,b,c,h-k)):continue
                q=w*F(comb(x,a)*comb(y,b)*comb(z,c),den);mass+=q;post[row["urn"],x-a,y-b,z-c]+=q
    old=predictive({"observation":doc["observation"],"block_draws":h})
    expected=sum(F(r["probability"]) for r in old["count_distribution"] if matches(tuple(r[n] for n in NAMES)))
    if mass!=expected:raise ArithmeticError("observed mass mismatch")
    if not mass:return {"status":"hold","reason":"impossible block observation","conditional_block_probability":"0"}
    source=defaultdict(F);nxt=defaultdict(F)
    for (u,x,y,z),w in post.items():
        q=w/mass;source[u]+=q;n=x+y+z
        if n:
            for label,v in zip(NAMES,(x,y,z)):nxt[label]+=q*F(v,n)
        else:nxt["unfilled"]+=q
    if sum(nxt.values())!=1 or sum(source.values())!=1:raise ArithmeticError("normalization")
    return {"status":"ready","conditional_block_probability":str(mass),"combined_probability_given_prior":str(mass*F(p["observed_event_probability_given_prior"])),"source_posterior":{u:str(v) for u,v in sorted(source.items())},
      "remaining_inventory":[{"urn":u,"remaining_first":x,"remaining_other":y,"remaining_neither":z,"probability":str(w/mass)} for (u,x,y,z),w in sorted(post.items()) if w],
      "next_draw":{q:str(nxt[q]) for q in NAMES}}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(100001)
        if len(b)>100000:raise ValueError("oversize")
        r=solve(json.loads(b,object_pairs_hook=unique))
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
    print(json.dumps(r,sort_keys=True,indent=2));return int(r["status"]=="hold")
if __name__=="__main__":raise SystemExit(main())
