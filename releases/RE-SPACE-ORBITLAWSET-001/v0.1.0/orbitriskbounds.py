"""Exact interval transition first-shortfall probabilities for lossless storage."""
from fractions import Fraction as F
import json
from pathlib import Path
import re
import sys


def bounded(x, lo, hi):
    if type(x) is not int or not lo <= x <= hi:
        raise ValueError(f"expected integer in [{lo}, {hi}]")
    return x


def prob(x):
    if type(x) not in (str, int) or not re.fullmatch(r"[0-9]{1,6}(?:/[1-9][0-9]{0,4}|\.[0-9]{1,5})?",str(x)):
        raise ValueError("expected rational probability")
    p=F(x)
    if not 0<=p<=1:
        raise ValueError("probability outside [0, 1]")
    return p


def optimize(row, values, maximize):
    # Feasible mass starts at lower endpoints. Exchange mass from a poorer
    # coefficient to a better unsaturated one until no exchange can help.
    left=1-sum(a for _,a,_,_ in row)
    result=sum((a*v for (_,a,_,_),v in zip(row,values)),F(0))
    for i in sorted(range(len(row)), key=lambda i:(-values[i] if maximize else values[i],i)):
        _,a,b,_=row[i]
        take=min(b-a,left)
        result += take*values[i]
        left -= take
        if not left:
            break
    if left:
        raise RuntimeError("invalid row residual")
    return result


def solve(data):
    if not isinstance(data,dict) or set(data)!={"states","start","max_capacity_j","steps","risk_limit","transitions"}:
        raise ValueError("expected states, start, max_capacity_j, steps, risk_limit and transitions")
    n=bounded(data["states"],1,12)
    start=bounded(data["start"],0,n-1)
    upper=bounded(data["max_capacity_j"],0,24)
    steps=bounded(data["steps"],0,16)
    limit=prob(data["risk_limit"])
    if not isinstance(data["transitions"],list) or len(data["transitions"])>64:
        raise ValueError("expected at most 64 transitions")
    graph=[[] for _ in range(n)]
    for row in data["transitions"]:
        if not isinstance(row,list) or len(row)!=5:
            raise ValueError("transition needs [source,destination,min_probability,max_probability,net_draw_j]")
        a,b=(bounded(x,0,n-1) for x in row[:2])
        lo,hi=(prob(x) for x in row[2:4])
        draw=bounded(row[4],-128,128)
        if hi<lo:
            raise ValueError("probability interval reversed")
        graph[a].append((b,lo,hi,draw))
    if any(not sum(lo for _,lo,_,_ in row)<=1<=sum(hi for _,_,hi,_ in row) for row in graph):
        raise ValueError("each probability row must admit total one")

    curve=[]
    for cap in range(upper+1):
        lo=[[F(0)]*(cap+1) for _ in graph]
        hi=[[F(0)]*(cap+1) for _ in graph]
        for _ in range(steps):
            nlo=[[] for _ in graph]
            nhi=[[] for _ in graph]
            for a,row in enumerate(graph):
                for e in range(cap+1):
                    left,right=[],[]
                    for b,_,_,draw in row:
                        remaining=e-draw
                        if remaining<0:
                            left.append(F(1));right.append(F(1))
                        else:
                            k=min(cap,remaining)
                            left.append(lo[b][k]);right.append(hi[b][k])
                    nlo[a].append(optimize(row,left,False))
                    nhi[a].append(optimize(row,right,True))
            lo,hi=nlo,nhi
        curve.append((cap,lo[start][cap],hi[start][cap]))
    answer=next((c for c,_,worst in curve if worst<=limit),None)
    return {"steps":steps,"risk_limit":str(limit),
            "minimum_robust_capacity_j":answer,
            "bounds_by_capacity":[[c,str(low),str(high)] for c,low,high in curve]}


def main():
    try:
        if len(sys.argv)!=2:
            raise ValueError("supply JSON input")
        with Path(sys.argv[1]).open("rb") as f:
            raw=f.read(65537)
        if len(raw)>65536:
            raise ValueError("JSON exceeds 64 KiB")
        print(json.dumps(solve(json.loads(raw)),indent=2))
        return 0
    except (ValueError,OSError,RecursionError) as e:
        print(f"orbitriskbounds: {e}",file=sys.stderr)
        return 2


if __name__=="__main__":
    raise SystemExit(main())
