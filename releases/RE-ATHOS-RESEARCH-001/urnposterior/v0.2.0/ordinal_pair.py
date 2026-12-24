"""Exact joint two-ordinal arrival after sequential observations of a finite urn."""
from collections import defaultdict
from fractions import Fraction as F
from math import comb
import argparse,json
from pathlib import Path
from sequential_blocks import solve as posterior
from ordinal_arrival import solve as marginal,C
from urnposterior import unique
def solve(d):
    if type(d)is not dict or set(d)!={"observations","ordinals","horizon"}:raise ValueError("invalid worksheet")
    o,h=d["ordinals"],d["horizon"]
    if type(o)is not list or len(o)!=2 or any(type(x)is not int for x in o) or not 1<=o[0]<o[1]<=1000 or type(h)is not int or not 0<=h<=1000:raise ValueError("invalid ordinals or horizon")
    k,l=o;p=posterior(d["observations"])
    if p["status"]!="ready":return p
    hist=defaultdict(F);src=defaultdict(F);work=0
    def add(u,key,w):
        if w<0:raise ArithmeticError("negative probability")
        if w:hist[key]+=w;src[u,key]+=w
    for r in p["remaining_inventory"]:
        n=r["remaining_first"]+r["remaining_other"]+r["remaining_neither"];y=r["remaining_other"];w=F(r["probability"]);u=r["urn"]
        if y<k:add(u,("insufficient_first",0,0),w);continue
        den=comb(n,y);limit=min(n,h);local=F(0)
        for i in range(k,min(limit,n-y+k)+1):
            work+=1
            if work>2_000_000:raise ValueError("workload limit")
            first=w*F(C(i-1,k-1)*C(n-i,y-k),den);local+=first
            if y<l:add(u,("insufficient_second",i,0),first);continue
            both=F(0)
            for j in range(i+l-k,min(limit,n-y+l)+1):
                work+=1
                if work>2_000_000:raise ValueError("workload limit")
                v=w*F(C(i-1,k-1)*C(j-i-1,l-k-1)*C(n-j,y-l),den)
                both+=v;add(u,("both",i,j),v)
            add(u,("second_pending",i,0),first-both)
        add(u,("insufficient_second" if y<l else "first_pending",0,0),w-local)
    if sum(hist.values())!=1:raise ArithmeticError("mass mismatch")
    # Independent one-ordinal implementation must match each projected arrival law.
    for idx,ordinal in ((1,k),(2,l)):
        m=marginal({"observations":d["observations"],"ordinal":ordinal,"horizon":h})
        projected=defaultdict(F)
        for (state,i,j),w in hist.items():
            t=i if idx==1 else j
            if t:projected["arrival",t]+=w
            elif state=="insufficient_first" or idx==2 and state=="insufficient_second":projected["insufficient",0]+=w
            else:projected["pending",0]+=w
        if {key:w for key,w in projected.items() if w}!={(x["state"],x["draw"] or 0):F(x["probability"]) for x in m["distribution"]}:raise ArithmeticError("ordinal marginal mismatch")
    complete=sum(w for (state,i,j),w in hist.items() if state=="both")
    ei=sum(w*i for (state,i,j),w in hist.items() if state=="both");ej=sum(w*j for (state,i,j),w in hist.items() if state=="both")
    eij=sum(w*i*j for (state,i,j),w in hist.items() if state=="both")
    return {"schema":"athos.urn-ordinal-pair.v1","status":"ready","ordinals":o,"horizon":h,"condition_probability":p["combined_probability_given_prior"],
      "both_arrived":str(complete),"mean_gap_given_both":str((ej-ei)/complete) if complete else None,
      "covariance_given_both":str(eij/complete-(ei/complete)*(ej/complete)) if complete else None,
      "distribution":[{"state":state,"draws":[i or None,j or None],"probability":str(w),"source_posterior":{u:str(src[u,(state,i,j)]/w) for u in sorted({r["urn"] for r in p["remaining_inventory"]})}}
        for (state,i,j),w in sorted(hist.items()) if w]}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
      with a.worksheet.open("rb") as f:b=f.read(100001)
      if len(b)>100000:raise ValueError("oversize")
      r=solve(json.loads(b,object_pairs_hook=unique));print(json.dumps(r,sort_keys=True,indent=2));return int(r["status"]=="hold")
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":raise SystemExit(main())
