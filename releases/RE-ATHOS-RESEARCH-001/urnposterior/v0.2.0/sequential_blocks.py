"""Exact sequential interval-observation filtering for a finite urn."""
from collections import defaultdict
from fractions import Fraction as F
from math import comb
from pathlib import Path
import argparse,json
from observed_inventory import solve as initial
from block_observed import solve as single,NAMES
from urnposterior import unique

def solve(d):
    if type(d)is not dict or set(d)!={"observation","blocks"}:raise ValueError("observation and blocks required")
    blocks=d["blocks"]
    if type(blocks)is not list or not 1<=len(blocks)<=32:raise ValueError("block number limit")
    for op in blocks:
        if type(op)is not dict or set(op)!={"block_draws","bounds"}:raise ValueError("invalid block")
        h=op["block_draws"];bounds=op["bounds"]
        if type(h)is not int or not 0<=h<=1000 or type(bounds)is not dict or set(bounds)!=set(NAMES):raise ValueError("invalid bounds")
        for v in bounds.values():
            if type(v)is not list or len(v)!=2 or any(type(x)is not int for x in v) or not 0<=v[0]<=v[1]<=h:raise ValueError("invalid interval")
    p=initial(d["observation"])
    if p["status"]!="ready":return p
    total=F(p["observed_event_probability_given_prior"]);mass=F(1);work=0
    hist={(r["urn"],r["remaining_first"],r["remaining_other"],r["remaining_neither"]):F(r["probability"]) for r in p["joint_inventory"]}
    timeline=[]
    for i,op in enumerate(blocks,1):
        h=op["block_draws"];b=op["bounds"];next_hist=defaultdict(F)
        for (u,x,y,z),w in hist.items():
            n=x+y+z;k=min(h,n)
            if not b["unfilled"][0]<=h-k<=b["unfilled"][1]:continue
            den=comb(n,k)
            for a in range(max(0,k-y-z,b["first_target"][0]),min(k,x,b["first_target"][1])+1):
                for v in range(max(0,k-a-z,b["other_target"][0]),min(k-a,y,b["other_target"][1])+1):
                    work+=1
                    if work>2_000_000:raise ValueError("workload limit")
                    t=k-a-v
                    if b["neither"][0]<=t<=b["neither"][1]:
                        next_hist[u,x-a,y-v,z-t]+=w*F(comb(x,a)*comb(y,v)*comb(z,t),den)
        new=sum(next_hist.values(),F(0));cond=new/mass
        if i==1:
            q=single({"observation":d["observation"],**op})
            if cond!=F(q.get("conditional_block_probability","0")):raise ArithmeticError("first block mismatch")
        if not new:return {"status":"hold","reason":"impossible block observation","first_impossible_block":i,"conditional_block_probability":"0","prior_timeline":timeline}
        if new>mass:raise ArithmeticError("mass increase")
        mass=new;hist=next_hist
        source=defaultdict(F)
        for (u,x,y,z),w in hist.items():source[u]+=w/mass
        timeline.append({"block":i,"conditional_probability":str(cond),"combined_probability_given_prior":str(total*mass),"source_posterior":{u:str(v) for u,v in sorted(source.items())}})
    nxt=defaultdict(F)
    for (u,x,y,z),w in hist.items():
        q=w/mass;n=x+y+z
        if n:
            for label,v in zip(NAMES,(x,y,z)):nxt[label]+=q*F(v,n)
        else:nxt["unfilled"]+=q
    if sum(nxt.values())!=1:raise ArithmeticError("normalization")
    return {"status":"ready","timeline":timeline,"combined_probability_given_prior":str(total*mass),
      "remaining_inventory":[{"urn":u,"remaining_first":x,"remaining_other":y,"remaining_neither":z,"probability":str(w/mass)} for (u,x,y,z),w in sorted(hist.items()) if w],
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
