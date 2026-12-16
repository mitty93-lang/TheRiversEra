"""Rational Bernstein enclosures of three-step orbital shortfall risk."""
from collections import defaultdict
from fractions import Fraction as F
from math import comb
import json
from pathlib import Path
import re
import sys


def integer(x,l,h):
    if type(x) is not int or not l<=x<=h:raise ValueError(f"integer required in [{l},{h}]")
    return x


def q(x):
    if type(x) not in (int,str) or not re.fullmatch(r"-?[0-9]{1,6}(?:/[1-9][0-9]{0,5}|\.[0-9]{1,6})?",str(x)):
        raise ValueError("expected bounded rational")
    return F(x)


def zero():return [F(0)]*4


def expression(graph,start,cap,steps):
    live={(start,cap):[F(1),F(0),F(0),F(0)]}
    for t in range(steps):
        later=defaultdict(zero)
        for (a,energy),coef in live.items():
            for b,draw,c,d in graph[a]:
                if draw>energy:continue
                row=later[b,min(cap,energy-draw)]
                for power in range(t+1):
                    row[power]+=coef[power]*c
                    row[power+1]+=coef[power]*d
        live=later
    return [F(i==0)-sum(v[i] for v in live.values()) for i in range(4)]


def controls(power,lo,hi):
    # Translate p=lo+(hi-lo)*u, then use u**j as a combination of B_k^3.
    w=hi-lo
    shift=[sum(power[i]*comb(i,j)*lo**(i-j)*w**j for i in range(j,4)) for j in range(4)]
    return tuple(sum(shift[j]*F(comb(i,j),comb(3,j)) for j in range(i+1)) for i in range(4))


def cut(beta):
    r1=[(a+b)/2 for a,b in zip(beta,beta[1:])]
    r2=[(a+b)/2 for a,b in zip(r1,r1[1:])]
    middle=(r2[0]+r2[1])/2
    return (beta[0],r1[0],r2[0],middle),(middle,r2[1],r1[2],beta[-1])


def enclose(power,left,right,depth):
    leaves=[(left,right,controls(power,left,right))]
    for _ in range(depth if left<right else 0):
        refined=[]
        for a,b,row in leaves:
            m=(a+b)/2;l,r=cut(row)
            refined.extend(((a,m,l),(m,b,r)))
        leaves=refined
    samples=[(row[0],a) for a,_,row in leaves]+[(leaves[-1][2][-1],right)]
    attained_min,at_min=min(samples)
    attained_max,at_max=max(samples,key=lambda x:(x[0],-x[1]))
    lowest=max(F(0),min(min(row) for _,_,row in leaves))
    highest=min(F(1),max(max(row) for _,_,row in leaves))
    if not lowest<=attained_min<=attained_max<=highest:
        raise ArithmeticError("inconsistent enclosure")
    return lowest,attained_min,at_min,attained_max,at_max,highest,len(leaves)


def solve(inp):
    if not isinstance(inp,dict) or set(inp)!={"states","start","capacity_j","steps","interval","outcomes","depth","risk_limit"}:
        raise ValueError("invalid keys")
    n=integer(inp["states"],1,16)
    start=integer(inp["start"],0,n-1)
    cap=integer(inp["capacity_j"],0,128)
    steps=integer(inp["steps"],0,3)
    depth=integer(inp["depth"],0,10)
    limits=inp["interval"]
    if not isinstance(limits,list) or len(limits)!=2:raise ValueError("expected two interval endpoints")
    lo,hi=map(q,limits);tol=q(inp["risk_limit"])
    if not 0<=lo<=hi<=1 or not 0<=tol<=1:raise ValueError("invalid probability interval or limit")
    rows=inp["outcomes"]
    if not isinstance(rows,list) or not 1<=len(rows)<=96:raise ValueError("expected one to 96 outcomes")
    graph=[[] for _ in range(n)]
    for row in rows:
        if not isinstance(row,list) or len(row)!=5:raise ValueError("expected [source,destination,draw,intercept,slope]")
        a=integer(row[0],0,n-1); b=integer(row[1],0,n-1); draw=integer(row[2],-128,128)
        c,d=map(q,row[3:])
        if not all(0<=c+d*p<=1 for p in (lo,hi)):raise ValueError("invalid affine probability")
        graph[a].append((b,draw,c,d))
    if any(sum(c for _,_,c,_ in row)!=1 or sum(d for _,_,_,d in row)!=0 for row in graph):
        raise ValueError("each row must sum identically to one")
    expr=expression(graph,start,cap,steps)
    l,al,pl,ah,ph,h,cells=enclose(expr,lo,hi,depth)
    decision="certified_at_or_below" if h<=tol else "witness_exceeds" if ah>tol else "unresolved"
    return {"steps":steps,"risk_polynomial":[str(v) for v in expr],"subintervals":cells,
            "minimum_enclosure":[str(l),str(al)],"minimum_sample_p":str(pl),
            "maximum_enclosure":[str(ah),str(h)],"maximum_sample_p":str(ph),
            "risk_limit":str(tol),"decision":decision}


def main():
    try:
        if len(sys.argv)!=2:raise ValueError("provide JSON input")
        with Path(sys.argv[1]).open("rb") as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError("input too large")
        print(json.dumps(solve(json.loads(raw)),sort_keys=True,indent=2));return 0
    except (ValueError,OSError,RecursionError) as e:
        print(f"cubicorbit: {e}",file=sys.stderr);return 2


if __name__=="__main__":raise SystemExit(main())
