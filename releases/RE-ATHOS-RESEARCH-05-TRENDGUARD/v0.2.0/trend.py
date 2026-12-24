"""Compare an exact robust trend to least squares on a small sample."""
import argparse
from fractions import Fraction as F
import json
from pathlib import Path
from statistics import median


def rational(s):
    if type(s) not in (int,str) or len(str(s))>32:
        raise ValueError("provide exact integers or quoted decimals/fractions")
    return F(s)


def fit(d):
    if not isinstance(d,dict) or set(d)!={"samples"}:
        raise ValueError("expected samples")
    raw=d["samples"]
    if not isinstance(raw,list) or not 2<=len(raw)<=200:
        raise ValueError("expected 2–200 samples")
    if any(not isinstance(p,list) or len(p)!=2 for p in raw):
        raise ValueError("each sample needs an x and y")
    pts=[tuple(map(rational,p)) for p in raw]
    x,y=zip(*pts)
    n=len(x)
    xc,yc=sum(x)/n,sum(y)/n
    var=sum((t-xc)**2 for t in x)
    if not var:
        raise ValueError("the sample requires two distinct x positions")
    s0=sum((p-xc)*(q-yc) for p,q in pts)/var
    b0=yc-s0*xc
    slopes=[(q-y[i])/(p-x[i]) for i in range(n) for p,q in pts[i+1:] if p!=x[i]]
    s1=median(slopes)
    b1=median([b-s1*a for a,b in pts])
    def stats(s,b):
        r=[q-(s*p+b) for p,q in pts]
        center=median(r)
        return {"slope":str(s),"intercept":str(b),"residual_median":str(center),
                "median_absolute_residual":str(median([abs(v) for v in r])),
                "residual_mad":str(median([abs(v-center) for v in r]))}
    return {"sample_count":n,"pair_slopes":len(slopes),"equal_position_pairs_skipped":n*(n-1)//2-len(slopes),
            "least_squares":stats(s0,b0),"median_slope":stats(s1,b1)}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("worksheet",type=Path)
    a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:
            b=f.read(32769)
        if len(b)>32768:
            raise ValueError("worksheet exceeds 32 KiB")
        print(json.dumps(fit(json.loads(b.decode("utf-8"))),indent=2,sort_keys=True))
    except (OSError,ValueError,ZeroDivisionError,RecursionError) as e:
        p.exit(2,f"worksheet error: {e}\n")


if __name__=="__main__":
    main()
