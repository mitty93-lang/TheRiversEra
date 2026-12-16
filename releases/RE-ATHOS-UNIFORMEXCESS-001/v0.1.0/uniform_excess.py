"""Exact overload probability and expected excess for independent uniform sums."""
from fractions import Fraction as F
from itertools import product
from math import factorial,prod
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from uniform_threshold import cdf

def solve(pairs,x):
    x=F(x); pairs=[(F(a),F(b)) for a,b in pairs]
    p=1-cdf(pairs,x)
    lo=sum(a for a,b in pairs); hi=sum(b for a,b in pairs)
    widths=[b-a for a,b in pairs]; n=len(widths)
    if x>=hi:e=F(0)
    elif x<=lo:e=(lo+hi)/2-x
    else:
        e=sum((-1)**sum(s)*max(0,hi-x-sum(w for w,t in zip(widths,s) if t))**(n+1)
              for s in product((0,1),repeat=n))/(factorial(n+1)*prod(widths))
    return dict(probability_above=str(p),expected_excess=str(e),mean_excess_when_above=str(e/p) if p else None)

if __name__=="__main__":
    try:
        with open(sys.argv[1],encoding="utf-8") as f: d=json.loads(f.read(32769))
        print(json.dumps(solve(d["supports"],d["threshold"]),indent=2,sort_keys=True))
    except (ValueError,TypeError,KeyError,IndexError,OSError,ZeroDivisionError) as e:raise SystemExit(str(e))
