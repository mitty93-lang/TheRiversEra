"""Exact conditional component means after a declared uniform-sum threshold."""
import json,sys
from fractions import Fraction as F
from itertools import product
from math import factorial,prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from uniform_threshold import cdf

def solve(supports,t):
    t=F(t); pairs=[(F(a),F(b)) for a,b in supports]
    p=1-cdf(pairs,t)
    if not p:return {"probability_above":"0","conditional_component_means":None}
    hi=sum(b for a,b in pairs);lo=sum(a for a,b in pairs)
    if t<=lo:means=[(a+b)/2 for a,b in pairs]
    else:
        w=[b-a for a,b in pairs];n=len(w);den=prod(w); area=[F(0)]*n
        for mask in product((0,1),repeat=n):
            q=max(F(0),hi-t-sum(u for u,m in zip(w,mask) if m))
            sign=(-1)**sum(mask)
            v=q**n/factorial(n); first=q**(n+1)/factorial(n+1)
            for i in range(n):area[i]+=sign*(first+(w[i]*v if mask[i] else 0))
        means=[b-k/(den*p) for (_,b),k in zip(pairs,area)]
    return dict(probability_above=str(p),conditional_component_means=list(map(str,means)),conditional_sum=str(sum(means)))

if __name__=="__main__":
    try:
        with open(sys.argv[1],encoding="utf-8") as f:d=json.loads(f.read(32769))
        print(json.dumps(solve(d["supports"],d["threshold"]),indent=2,sort_keys=True))
    except (ValueError,TypeError,KeyError,IndexError,OSError,ZeroDivisionError) as e:raise SystemExit(str(e))
