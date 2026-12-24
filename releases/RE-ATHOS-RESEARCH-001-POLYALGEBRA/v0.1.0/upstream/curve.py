"""Exact two-dimensional Bézier subdivision worksheet."""
from fractions import Fraction as F
from pathlib import Path
import argparse
import json


def number(x):
    if type(x) not in (str, int) or len(str(x)) > 80:
        raise ValueError("coordinates and t must be integer or rational strings")
    return F(x)


def blend(a, b, t):
    return tuple((1-t)*x+t*y for x,y in zip(a,b))


def split(p, t):
    left, right = [p[0]], [p[-1]]
    while len(p)>1:
        p = [blend(a,b,t) for a,b in zip(p,p[1:])]
        left.append(p[0])
        right.append(p[-1])
    return left, right[::-1]


def compute(raw):
    if type(raw) is not dict or set(raw)!={"points","t"}:
        raise ValueError("expected exactly points and t")
    p=raw["points"]
    if type(p) is not list or not 2<=len(p)<=13 or any(type(q) is not list or len(q)!=2 for q in p):
        raise ValueError("expected 2 to 13 two-coordinate control points")
    p=[tuple(number(x) for x in q) for q in p]
    t=number(raw["t"])
    if not 0<=t<=1:
        raise ValueError("t must be inside [0, 1]")
    left,right=split(p,t)
    n=len(p)-1
    derivative=split([tuple(n*(y-x) for x,y in zip(a,b)) for a,b in zip(p,p[1:])],t)[0][-1]
    def box(q):
        return [min(v[i] for v in q) for i in range(2)]+[max(v[i] for v in q) for i in range(2)]
    def serial(v):
        return str(v) if isinstance(v,F) else [serial(x) for x in v]
    return {k:serial(v) for k,v in {"point":left[-1],"tangent":derivative,
     "left_controls":left,"right_controls":right,"left_enclosure":box(left),"right_enclosure":box(right)}.items()}


def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("worksheet",type=Path)
    args=a.parse_args()
    try:
        with args.worksheet.open('rb') as f:
            b=f.read(16385)
        if len(b)>16384:
            raise ValueError("worksheet exceeds 16 KiB")
        print(json.dumps(compute(json.loads(b)),indent=2,sort_keys=True))
    except (ValueError, OSError, ZeroDivisionError, RecursionError) as e:
        a.exit(2,f"worksheet error: {e}\n")


if __name__=="__main__":
    main()
