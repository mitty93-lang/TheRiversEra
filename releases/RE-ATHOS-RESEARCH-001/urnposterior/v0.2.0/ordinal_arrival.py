"""Exact future ordinal target arrival from a sequential finite-urn posterior."""
from collections import defaultdict
from fractions import Fraction as F
from math import comb
from pathlib import Path
import argparse,json
from sequential_blocks import solve as posterior
from urnposterior import unique
def C(n,k):return comb(n,k) if 0<=k<=n else 0
def solve(d):
    if type(d)is not dict or set(d)!={"observations","ordinal","horizon"}:raise ValueError("observations, ordinal and horizon required")
    k,h=d["ordinal"],d["horizon"]
    if type(k)is not int or not 1<=k<=1000 or type(h)is not int or not 0<=h<=1000:raise ValueError("invalid horizon or ordinal")
    p=posterior(d["observations"])
    if p["status"]!="ready":return p
    hist=defaultdict(F);src=defaultdict(F);work=0
    for r in p["remaining_inventory"]:
        n=r["remaining_first"]+r["remaining_other"]+r["remaining_neither"];y=r["remaining_other"];w=F(r["probability"]);u=r["urn"]
        if y<k:
            hist["insufficient",0]+=w;src[u,"insufficient",0]+=w;continue
        local=F(0);limit=min(n,h);den=comb(n,y)
        for t in range(k,min(limit,n-y+k)+1):
            work+=1
            if work>2_000_000:raise ValueError("workload limit")
            v=w*F(C(t-1,k-1)*C(n-t,y-k),den)
            if v:hist["arrival",t]+=v;src[u,"arrival",t]+=v;local+=v
        # Independent fixed-horizon hypergeometric tail checks the order-statistic identity.
        tail=sum(F(C(y,j)*C(n-y,limit-j),C(n,limit)) for j in range(k,min(y,limit)+1))
        if local!=w*tail:raise ArithmeticError("ordinal/CDF mismatch")
        pending=w-local
        if pending:
            if n<=h:raise ArithmeticError("sufficient inventory must arrive before exhaustion")
            hist["pending",0]+=pending;src[u,"pending",0]+=pending
    if sum(hist.values())!=1:raise ArithmeticError("probability mass")
    arrivals=sum(w for (state,t),w in hist.items() if state=="arrival")
    return {"schema":"athos.urn-ordinal-arrival.v1","status":"ready",
      "condition_probability":p["combined_probability_given_prior"],"ordinal":k,"horizon":h,
      "arrived":str(arrivals),"insufficient_inventory":str(hist["insufficient",0]),"pending_after_horizon":str(hist["pending",0]),
      "mean_draw_given_arrival":str(sum(t*w for (state,t),w in hist.items() if state=="arrival")/arrivals) if arrivals else None,
      "distribution":[{"state":state,"draw":t if state=="arrival" else None,"probability":str(w),
          "source_posterior":{u:str(src[u,state,t]/w) for u in sorted({r["urn"] for r in p["remaining_inventory"]})}}
         for (state,t),w in sorted(hist.items()) if w]}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
      with a.worksheet.open("rb") as f:raw=f.read(100001)
      if len(raw)>100000:raise ValueError("oversize")
      r=solve(json.loads(raw,object_pairs_hook=unique));print(json.dumps(r,sort_keys=True,indent=2));return int(r["status"]=="hold")
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":raise SystemExit(main())
