"""Exact predictive block-count law after an observed first arrival."""
from collections import defaultdict
from fractions import Fraction as F
from math import comb
from pathlib import Path
import argparse,json
from observed_inventory import solve as posterior
from urnposterior import unique

def solve(d):
    if type(d) is not dict or set(d)!={"observation","block_draws"}: raise ValueError("observation and block_draws required")
    h=d["block_draws"]
    if type(h) is not int or not 0<=h<=1000:raise ValueError("block draws out of range")
    p=posterior(d["observation"])
    if p["status"]!="ready":return p
    joint=defaultdict(F);work=0
    for row in p["joint_inventory"]:
        x,y,o=(row["remaining_"+k] for k in ("first","other","neither"))
        n=x+y+o;k=min(h,n);den=comb(n,k);q=F(row["probability"])
        for a in range(max(0,k-y-o),min(k,x)+1):
            for b in range(max(0,k-a-o),min(k-a,y)+1):
                work+=1
                if work>2_000_000:raise ValueError("block workload limit")
                c=k-a-b
                joint[row["urn"],a,b,c,h-k]+=q*F(comb(x,a)*comb(y,b)*comb(o,c),den)
    marg=defaultdict(F);source=defaultdict(F);expect=[F(0)]*4
    for (u,a,b,c,e),w in joint.items():
        marg[a,b,c,e]+=w;source[u]+=w
        for i,v in enumerate((a,b,c,e)):expect[i]+=w*v
    if sum(marg.values())!=1 or source!={u:F(v) for u,v in p["source_posterior"].items()} or sum(expect)!=h:
        raise ArithmeticError("block normalization")
    if h==1:
        for key,k in (("first_target",(1,0,0,0)),("other_target",(0,1,0,0)),("neither",(0,0,1,0)),("exhausted",(0,0,0,1))):
            if marg.get(k,F(0))!=F(p["next_draw"][key]):raise ArithmeticError("one draw mismatch")
    names=("first_target","other_target","neither","unfilled")
    return {"status":"ready","block_draws":h,"observed_event_probability_given_prior":p["observed_event_probability_given_prior"],"source_posterior":p["source_posterior"],
      "count_distribution":[dict(zip(names,(a,b,c,e)))|{"probability":str(w),"source_given_counts":{u:str(joint.get((u,a,b,c,e),F(0))/w) for u in sorted(source)}} for (a,b,c,e),w in sorted(marg.items())],
      "expected_counts":dict(zip(names,map(str,expect))),"probability_any_other":str(sum(w for (a,b,c,e),w in marg.items() if b>0)),
      "probability_unfilled":str(sum(w for (a,b,c,e),w in marg.items() if e>0))}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(100001)
        if len(b)>100000:raise ValueError("oversize")
        r=solve(json.loads(b,object_pairs_hook=unique))
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
    print(json.dumps(r,sort_keys=True,indent=2));return int(r["status"]=="hold")
if __name__=="__main__":raise SystemExit(main())
