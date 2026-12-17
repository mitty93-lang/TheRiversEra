"""Exact severity spread for exceedance of independent uniform sums."""
from fractions import Fraction as F
from itertools import product
from math import factorial,prod
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from uniform_threshold import cdf

def solve(supports,t):
    pairs=[(F(a),F(b)) for a,b in supports];t=F(t);n=len(pairs)
    p=1-cdf(pairs,t)
    if not p:return dict(probability_above="0",expected_squared_excess="0",conditional_variance=None)
    w=[b-a for a,b in pairs];h=sum(b for a,b in pairs)
    m=[F(0),F(0)]
    for mask in product((0,1),repeat=n):
        q=max(F(0),h-t-sum(u for u,b in zip(w,mask) if b));s=(-1)**sum(mask)
        for k in (1,2):m[k-1]+=s*factorial(k)*q**(n+k)/factorial(n+k)
    a,b=[z/prod(w) for z in m]
    return dict(probability_above=str(p),expected_squared_excess=str(b),conditional_variance=str(b/p-(a/p)**2))
if __name__=="__main__":
    try:
        with open(sys.argv[1],encoding="utf-8") as f:d=json.loads(f.read(32769))
        if set(d)!={"supports","threshold"}:raise ValueError("unknown fields")
        print(json.dumps(solve(d["supports"],d["threshold"]),indent=2))
    except (ValueError,TypeError,IndexError,KeyError,OSError,ZeroDivisionError) as e:raise SystemExit(str(e))
