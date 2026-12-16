"""Exact quadratic shortfall risk under a globally shared orbital parameter."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import re
import sys


def integer(x,l,h):
    if type(x) is not int or not l<=x<=h:
        raise ValueError(f"expected integer in [{l},{h}]")
    return x


def rational(x):
    if type(x) not in (int,str) or not re.fullmatch(r"-?[0-9]{1,6}(?:/[1-9][0-9]{0,5}|\.[0-9]{1,6})?",str(x)):
        raise ValueError("expected bounded rational")
    return F(x)


def zero():
    return [F(0)]*4


def solve(data):
    if not isinstance(data,dict) or set(data)!={"states","start","capacity_j","steps","interval","outcomes"}:
        raise ValueError("expected states, start, capacity_j, steps, interval, outcomes")
    n=integer(data["states"],1,24)
    start=integer(data["start"],0,n-1)
    cap=integer(data["capacity_j"],0,128)
    steps=integer(data["steps"],0,2)
    iv=data["interval"]
    if not isinstance(iv,list) or len(iv)!=2:
        raise ValueError("interval must contain two rational endpoints")
    lo,hi=map(rational,iv)
    if not 0<=lo<=hi<=1:
        raise ValueError("shared parameter interval must lie within [0,1]")
    rows=data["outcomes"]
    if not isinstance(rows,list) or not 1<=len(rows)<=96:
        raise ValueError("expected one to 96 outcomes")
    graph=[[] for _ in range(n)]
    for row in rows:
        if not isinstance(row,list) or len(row)!=5:
            raise ValueError("outcome needs [source,destination,net_draw_j,intercept,slope]")
        a,b=(integer(v,0,n-1) for v in row[:2])
        draw=integer(row[2],-128,128)
        c,d=map(rational,row[3:])
        if not all(0<=c+d*p<=1 for p in (lo,hi)):
            raise ValueError("outcome probability is invalid on the interval")
        graph[a].append((b,draw,c,d))
    if any(sum(c for _,_,c,_ in row)!=1 or sum(d for _,_,_,d in row)!=0 for row in graph):
        raise ValueError("the affine probabilities must sum identically to one in every row")
    # Coefficient order: 1, p_first, p_second, p_first * p_second.
    live={(start,cap):[F(1),F(0),F(0),F(0)]}
    for t in range(steps):
        next_live=defaultdict(zero)
        for (origin,e),(v0,v1,_,_) in live.items():
            for dest,draw,c,d in graph[origin]:
                if draw>e:continue
                item=next_live[dest,min(cap,e-draw)]
                row=(v0*c,v0*d,F(0),F(0)) if t==0 else (v0*c,v1*c,v0*d,v1*d)
                for i,x in enumerate(row):item[i]+=x
        live=next_live
    k,a,b,c=tuple(F(i==0)-sum(v[i] for v in live.values()) for i in range(4))
    linear=a+b
    def fixed(p):return k+linear*p+c*p*p
    def time(p,q):return k+a*p+b*q+c*p*q
    stationary=-linear/(2*c) if c else None
    points=sorted({lo,hi}|({stationary} if stationary is not None and lo<stationary<hi else set()))
    fixed_out=[(fixed(p),p) for p in points]
    timing_out=[(time(p,q),p,q) for p,q in product((lo,hi),repeat=2)]
    fl,pl=min(fixed_out); fh,ph=max(fixed_out,key=lambda x:(x[0],-x[1]))
    tl,ql,rl=min(timing_out);th,qh,rh=max(timing_out,key=lambda x:(x[0],-x[1],-x[2]))
    if not 0<=tl<=fl<=fh<=th<=1:
        raise ArithmeticError("inconsistent risk bounds")
    return {"steps":steps,"fixed_polynomial":[str(k),str(linear),str(c)],
            "by_step_polynomial":[str(x) for x in (k,a,b,c)],
            "interior_stationary_p":str(stationary) if stationary in points and lo<stationary<hi else None,
            "fixed_risk":{"minimum":str(fl),"minimum_p":str(pl),"maximum":str(fh),"maximum_p":str(ph)},
            "by_step_risk":{"minimum":str(tl),"minimum_p_by_step":[str(x) for x in (ql,rl)[:steps]],
                            "maximum":str(th),"maximum_p_by_step":[str(x) for x in (qh,rh)[:steps]]},
            "upper_relaxation_gap":str(th-fh)}


def main():
    try:
        if len(sys.argv)!=2:raise ValueError("provide JSON input")
        with Path(sys.argv[1]).open("rb") as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError("input too large")
        print(json.dumps(solve(json.loads(raw)),sort_keys=True,indent=2))
        return 0
    except (ValueError,OSError,RecursionError) as e:
        print(f"paramorbit: {e}",file=sys.stderr);return 2

if __name__=="__main__":raise SystemExit(main())
