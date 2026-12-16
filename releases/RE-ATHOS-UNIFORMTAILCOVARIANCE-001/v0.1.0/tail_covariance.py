"""Exact conditional covariance of distinct declared independent uniforms."""
from fractions import Fraction as F
from itertools import product
from math import factorial,prod
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from uniform_threshold import cdf
def solve(supports,t,i,j):
    pairs=[(F(a),F(b)) for a,b in supports];t=F(t);n=len(pairs)
    if type(i) is not int or type(j) is not int or i==j or not 0<=i<n or not 0<=j<n:raise ValueError("distinct valid coordinate indices required")
    p=1-cdf(pairs,t)
    if not p:return dict(probability_above="0",conditional_covariance=None)
    hi=sum(b for a,b in pairs);lo=sum(a for a,b in pairs)
    if t<=lo:return dict(probability_above="1",conditional_covariance="0")
    w=[b-a for a,b in pairs];di=F(0);dj=F(0);dij=F(0)
    for bits in product((0,1),repeat=n):
        q=max(F(0),hi-t-sum(v for v,m in zip(w,bits) if m))
        sign=(-1)**sum(bits);f=q**n/factorial(n);m=q**(n+1)/factorial(n+1);cross=q**(n+2)/factorial(n+2)
        x,y=w[i]*bits[i],w[j]*bits[j]
        di+=sign*(m+x*f);dj+=sign*(m+y*f);dij+=sign*(cross+(x+y)*m+x*y*f)
    den=p*prod(w)
    return dict(probability_above=str(p),conditional_covariance=str(dij/den-(di/den)*(dj/den)))

if __name__=="__main__":
    try:
        with open(sys.argv[1],encoding="utf-8") as f:r=json.loads(f.read(32769))
        print(json.dumps(solve(r["supports"],r["threshold"],r["i"],r["j"]),indent=2))
    except (ValueError,TypeError,KeyError,IndexError,OSError,ZeroDivisionError) as e:raise SystemExit(str(e))
