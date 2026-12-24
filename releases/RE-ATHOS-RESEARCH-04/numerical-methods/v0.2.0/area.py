"""Integrate ordered sampled values by exact linear and quadratic rules."""
import argparse
from fractions import Fraction as F
import json
from pathlib import Path


def ratio(x):
    if type(x) not in (int,str) or len(str(x))>64:
        raise ValueError("use integers or quoted exact fractions/decimals")
    return F(x)


def integral3(samples):
    # Integrate the interpolating polynomial locally from x0 to x2.
    (x0,y0),(x1,y1),(x2,y2)=samples
    h=x1-x0
    H=x2-x0
    first=(y1-y0)/h
    second=((y2-y1)/(x2-x1)-first)/H
    return y0*H+first*H**2/2+second*(H**3/3-h*H**2/2)


def integral2(a,b):
    return (b[0]-a[0])*(b[1]+a[1])/2


def evaluate(obj):
    if type(obj) is not dict or set(obj)!={"samples"}:
        raise ValueError("expected samples")
    raw=obj["samples"]
    if type(raw) is not list or not 2<=len(raw)<=1000 or any(type(p) is not list or len(p)!=2 for p in raw):
        raise ValueError("expected 2–1000 [coordinate, value] samples")
    p=[tuple(map(ratio,point)) for point in raw]
    if any(b[0]<=a[0] for a,b in zip(p,p[1:])):
        raise ValueError("coordinates must strictly increase")
    trap=sum((integral2(a,b) for a,b in zip(p,p[1:])),F(0))
    estimate=F(0)
    intervals=[]
    for i in range(0,len(p)-1,2):
        group=p[i:i+3]
        ar=integral3(group) if len(group)==3 else integral2(*group)
        estimate+=ar
        intervals.append({"from":str(group[0][0]),"to":str(group[-1][0]),
                          "method":"quadratic" if len(group)==3 else "linear_tail","area":str(ar)})
    return {"linear_area":str(trap),"mixed_area":str(estimate),
            "difference":str(estimate-trap),"panels":intervals}


def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("worksheet",type=Path)
    args=a.parse_args()
    try:
        with args.worksheet.open("rb") as f:
            text=f.read(131073)
        if len(text)>131072:
            raise ValueError("worksheet exceeds 128 KiB")
        print(json.dumps(evaluate(json.loads(text)),indent=2,sort_keys=True))
    except (ValueError,OSError,ZeroDivisionError,RecursionError) as e:
        a.exit(2,f"worksheet error: {e}\n")


if __name__=="__main__":
    main()
