"""Exact finite stationary-law shortfall risk versus a rectangular relaxation."""
from collections import defaultdict
from fractions import Fraction as F
import json
from pathlib import Path
import re
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from orbitriskbounds import bounded,prob,solve as rectangle_bounds


def stationary(rows, states, start, cap, steps, law):
    graph=[[] for _ in range(states)]
    for (a,b,draw),q in zip(rows,law):
        if q:
            graph[a].append((b,draw,q))
    alive={(start,cap):F(1)}
    for _ in range(steps):
        next_alive=defaultdict(F)
        for (a,e),weight in alive.items():
            for b,draw,q in graph[a]:
                if e>=draw:
                    next_alive[b,min(cap,e-draw)] += weight*q
        alive=next_alive
    return 1-sum(alive.values(),F(0))


def solve(data):
    if not isinstance(data,dict) or set(data)!={"states","start","max_capacity_j","steps","risk_limit","outcomes","laws"}:
        raise ValueError("expected states, start, max_capacity_j, steps, risk_limit, outcomes and laws")
    n=bounded(data["states"],1,12)
    start=bounded(data["start"],0,n-1)
    cap=bounded(data["max_capacity_j"],0,24)
    steps=bounded(data["steps"],0,16)
    limit=prob(data["risk_limit"])
    if not isinstance(data["outcomes"],list) or not 1<=len(data["outcomes"])<=64:
        raise ValueError("expected one to 64 outcomes")
    outcomes=[]
    by_origin=[[] for _ in range(n)]
    for i,row in enumerate(data["outcomes"]):
        if not isinstance(row,list) or len(row)!=3:
            raise ValueError("outcome needs [source,destination,net_draw_j]")
        a,b=(bounded(x,0,n-1) for x in row[:2])
        draw=bounded(row[2],-128,128)
        outcomes.append((a,b,draw));by_origin[a].append(i)
    if not isinstance(data["laws"],dict) or not 1<=len(data["laws"])<=12:
        raise ValueError("expected one to 12 named stationary laws")
    parsed={}
    for name,probs in sorted(data["laws"].items()):
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,31}",name):
            raise ValueError("invalid law label")
        if not isinstance(probs,list) or len(probs)!=len(outcomes):
            raise ValueError("each law needs one probability per outcome")
        q=list(map(prob,probs))
        if any(sum(q[i] for i in inds)!=1 for inds in by_origin):
            raise ValueError("every state's probabilities must sum to one in every law")
        parsed[name]=q

    rectangle=[]
    for i,(a,b,draw) in enumerate(outcomes):
        symbols=data["laws"]
        lo=min(parsed,key=lambda k:parsed[k][i])
        hi=max(parsed,key=lambda k:parsed[k][i])
        rectangle.append([a,b,symbols[lo][i],symbols[hi][i],draw])
    bounds=rectangle_bounds({"states":n,"start":start,"max_capacity_j":cap,
                             "steps":steps,"risk_limit":data["risk_limit"],"transitions":rectangle})
    summaries=[]
    fixed_choice=None
    for c,low,high in bounds["bounds_by_capacity"]:
        observed={name:stationary(outcomes,n,start,c,steps,q) for name,q in parsed.items()}
        l,h=min(observed.values()),max(observed.values())
        if not F(low)<=l<=h<=F(high):
            raise ArithmeticError("stationary law risk outside rectangular relaxation")
        if fixed_choice is None and h<=limit:
            fixed_choice=c
        summaries.append({"capacity_j":c,"fixed_interval":[str(l),str(h)],
                          "low_laws":[k for k,v in observed.items() if v==l],
                          "high_laws":[k for k,v in observed.items() if v==h],
                          "risk_by_law":{k:str(v) for k,v in observed.items()},
                          "rectangular_interval":[low,high],
                          "relaxation_upper_gap":str(F(high)-h)})
    return {"steps":steps,"risk_limit":str(limit),"fixed_minimum_capacity_j":fixed_choice,
            "rectangular_minimum_capacity_j":bounds["minimum_robust_capacity_j"],
            "capacity_results":summaries}


def main():
    try:
        if len(sys.argv)!=2:raise ValueError("provide one JSON path")
        with Path(sys.argv[1]).open("rb") as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError("input too large")
        print(json.dumps(solve(json.loads(raw)),indent=2,sort_keys=True))
        return 0
    except (ValueError,OSError,RecursionError) as e:
        print(f"orbitlawset: {e}",file=sys.stderr)
        return 2

if __name__=="__main__":raise SystemExit(main())
