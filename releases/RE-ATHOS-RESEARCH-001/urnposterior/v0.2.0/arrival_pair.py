"""Exact joint first and both-group arrival times in finite classroom urns."""
from fractions import Fraction as F
from itertools import product
from collections import defaultdict
from math import comb,prod
from pathlib import Path
import argparse,json
from urnposterior import solve as validate,key,unique

def solve(d):
    if type(d)is not dict or set(d)!={"evidence","target_groups","horizon"}:raise ValueError("invalid worksheet")
    a=d["evidence"]
    if type(a)is not dict or set(a)!={"urns","draws","groups"}:raise ValueError("invalid evidence")
    validate({"urns":a["urns"],"observations":[]})
    k=a["draws"];gs=a["groups"];ts=d["target_groups"];h=d["horizon"]
    if type(k)is not int or not 0<=k<=50 or type(gs)is not list or not 1<=len(gs)<=3:raise ValueError("invalid bounds")
    if type(ts)is not list or len(ts)!=2 or any(type(x)is not int or not 0<=x<=len(gs) for x in ts) or ts[0]==ts[1] or type(h)is not int or not 1<=h<=50:raise ValueError("invalid target or horizon")
    colors={c for u in a["urns"] for c in u["contents"]};seen=set();sets=[]
    for g in gs:
        if type(g)is not dict or set(g)!={"colors","min","max"} or type(g["colors"])is not list or not g["colors"]:raise ValueError("group fields")
        s=set(map(key,g["colors"]))
        if len(s)!=len(g["colors"]) or not s<=colors or seen&s:raise ValueError("groups must be distinct known colors")
        if any(type(g[t])is not int for t in ("min","max")) or not 0<=g["min"]<=g["max"]<=k:raise ValueError("group count interval")
        seen|=s;sets.append(s)
    sets.append(colors-seen);weights=defaultdict(F)
    for u in a["urns"]:
        n=sum(u["contents"].values())
        if n<k:continue
        sizes=[sum(u["contents"].get(c,0) for c in s) for s in sets]
        for sel in product(*(range(g["min"],min(g["max"],z)+1) for g,z in zip(gs,sizes))):
            rem=k-sum(sel)
            if not 0<=rem<=sizes[-1]:continue
            draws=(*sel,rem);mass=F(u["prior"])*F(prod(comb(z,j) for z,j in zip(sizes,draws)),comb(n,k))
            weights[n-k,sizes[ts[0]]-draws[ts[0]],sizes[ts[1]]-draws[ts[1]]]+=mass
    ev=sum(weights.values())
    if ev==0:return {"status":"hold","evidence_probability":"0","arrivals":None}
    if len(weights)*h*h>2_000_000:raise ValueError("workload limit")
    hist=defaultdict(F);exhausted=pending=F(0)
    for (n,x,y),w in weights.items():
        alive=w;local=F(0)
        for i in range(min(n,h)):
            if alive==0:break
            for which,(first,other) in enumerate(((x,y),(y,x))):
                started=alive*F(first,n-i)
                for j in range(i+1,min(n,h)):
                    if not started:break
                    hit=started*F(other,n-j);hist[which,i+1,j+1]+=hit;local+=hit;started-=hit
            alive-=alive*F(x+y,n-i)
        t=min(n,h);den=comb(n,t)
        cdf=1-F(comb(n-x,t) if t<=n-x else 0,den)-F(comb(n-y,t) if t<=n-y else 0,den)+F(comb(n-x-y,t) if t<=n-x-y else 0,den)
        if local!=w*cdf:raise ArithmeticError("completion inclusion-exclusion mismatch")
        if n<=h:exhausted+=w-local
        else:pending+=w-local
    if sum(hist.values())+exhausted+pending!=ev:raise ArithmeticError("mass mismatch")
    completion=[F(0)]*h;gap=defaultdict(F)
    for (g,i,j),w in hist.items():completion[j-1]+=w/ev;gap[j-i]+=w/ev
    return {"status":"ready","evidence_probability":str(ev),"arrivals":{"joint":[{"first_target":g,"first_draw":i,"both_draw":j,"probability":str(w/ev)} for (g,i,j),w in sorted(hist.items()) if w],"gap_on_completion":[{"draw_gap":i,"probability":str(w)} for i,w in sorted(gap.items()) if w],"both_completed":str(sum(completion)),"completion_by_draw":list(map(str,completion)),"incomplete_exhausted":str(exhausted/ev),"incomplete_remaining":str(pending/ev)}}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(100001)
        if len(b)>100000:raise ValueError("oversize")
        r=solve(json.loads(b,object_pairs_hook=unique))
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
    print(json.dumps(r,sort_keys=True,indent=2));return int(r["status"]=="hold")
if __name__=="__main__":raise SystemExit(main())
