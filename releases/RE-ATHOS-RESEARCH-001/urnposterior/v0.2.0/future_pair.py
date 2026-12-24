"""Exact joint law of two future other-target counts after interval observations."""
from collections import defaultdict
from fractions import Fraction as F
from math import comb
from pathlib import Path
import argparse,json
from sequential_blocks import solve as posterior
from urnposterior import unique

def solve(d):
    if type(d)is not dict or set(d)!={"observations","future_draws"}:raise ValueError("observations and future_draws required")
    h=d["future_draws"]
    if type(h)is not list or len(h)!=2 or any(type(x)is not int or not 0<=x<=1000 for x in h):raise ValueError("two horizons required")
    p=posterior(d["observations"])
    if p["status"]!="ready":return p
    joint=defaultdict(F);source=defaultdict(F);work=0
    for r in p["remaining_inventory"]:
        n=r["remaining_first"]+r["remaining_other"]+r["remaining_neither"];y=r["remaining_other"];w=F(r["probability"])
        k=min(h[0],n);l=min(h[1],n-k)
        for a in range(max(0,k-(n-y)),min(k,y)+1):
            q=w*F(comb(y,a)*comb(n-y,k-a),comb(n,k))
            for b in range(max(0,l-(n-k-y+a)),min(l,y-a)+1):
                work+=1
                if work>2_000_000:raise ValueError("workload limit")
                t=q*F(comb(y-a,b)*comb(n-k-y+a,l-b),comb(n-k,l))
                key=(a,b,h[0]-k,h[1]-l)
                joint[key]+=t;source[r["urn"],key]+=t
    if sum(joint.values())!=1:raise ArithmeticError("normalization")
    ea=sum(w*k[0] for k,w in joint.items());eb=sum(w*k[1] for k,w in joint.items())
    eab=sum(w*k[0]*k[1] for k,w in joint.items())
    return {"status":"ready","condition_probability":p["combined_probability_given_prior"],"future_draws":h,
      "expected_other_counts":[str(ea),str(eb)],"covariance":str(eab-ea*eb),
      "probability_both_positive":str(sum(w for k,w in joint.items() if k[0] and k[1])),
      "distribution":[{"other_counts":list(k[:2]),"unfilled":list(k[2:]),"probability":str(w),
          "source_given_counts":{u:str(source[u,k]/w) for u in sorted({r["urn"] for r in p["remaining_inventory"]})}} for k,w in sorted(joint.items()) if w]}
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("worksheet",type=Path);a=ap.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(100001)
        if len(b)>100000:raise ValueError("oversize")
        r=solve(json.loads(b,object_pairs_hook=unique))
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:ap.exit(2,str(e)+"\n")
    print(json.dumps(r,sort_keys=True,indent=2));return int(r["status"]=="hold")
if __name__=="__main__":raise SystemExit(main())
