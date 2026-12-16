"""Exact two-objective frontier for ideal static tether chains with interface loads."""
from fractions import Fraction as F
from itertools import product
from math import prod
from pathlib import Path
import json
import re
import sys

def value(x):
    if type(x) is int and abs(x)<=10**6:
        return F(x)
    if type(x) is str and re.fullmatch(r"-?[0-9]{1,7}(?:/[1-9][0-9]{0,5}|\.[0-9]{1,6})?",x):
        return F(x)
    raise ValueError("expected bounded rational")

def prune(states):
    frontier=[]
    best=None
    for state in sorted(states):
        if best is None or state[1]<best:
            frontier.append(state)
            best=state[1]
    return frontier

def solve(spec):
    if not isinstance(spec,dict) or set(spec)!={"initial_force","terminal_force_cap","chains"}:
        raise ValueError("expected initial_force, terminal_force_cap and chains")
    force=value(spec["initial_force"])
    cap=None if spec["terminal_force_cap"] is None else value(spec["terminal_force_cap"])
    raw=spec["chains"]
    if force<=0 or (cap is not None and cap<=0) or not isinstance(raw,list) or not 1<=len(raw)<=5:
        raise ValueError("invalid force or chain count")
    chains=[]
    for chain in raw:
        if not isinstance(chain,list) or not 1<=len(chain)<=15:
            raise ValueError("expected nonempty bounded chain")
        steps=[]
        for step in chain:
            if not isinstance(step,list) or len(step)!=3:
                raise ValueError("expected acceleration, mass coefficient and entering point load")
            g,w,load=map(value,step)
            if w<=0 or load<0 or 1+g*w<=0:
                raise ValueError("positive mass and transfer multipliers and nonnegative point loads required")
            steps.append((w,load,1+g*w))
        chains.append(steps)
    end=tuple(map(len,chains))
    if sum(end)>15 or prod(x+1 for x in end)>5000:
        raise ValueError("precedence grid exceeds limit")
    start=(0,)*len(end)
    table={start:[(force,F(0),())]}
    generated=0
    for state in product(*(range(n+1) for n in end)):
        if state==start:
            continue
        candidates=[]
        for ci,n in enumerate(state):
            if not n:continue
            prev=state[:ci]+(n-1,)+state[ci+1:]
            w,load,mult=chains[ci][n-1]
            for f,m,order in table[prev]:
                generated+=1
                if generated>100_000:
                    raise ValueError("frontier transition budget exceeded")
                entering=f+load
                candidates.append((entering*mult,m+entering*w,order+((ci+1,n),)))
        table[state]=prune(candidates)
    def show(s):
        f,m,path=s
        return {"terminal_force":str(f),"mass":str(m),"order":[list(p) for p in path]}
    finals=table[end]
    limit=[s for s in finals if cap is None or s[0]<=cap]
    winner=min(limit,key=lambda s:(s[1],s[0],s[2]),default=None)
    return {"frontier":[show(s) for s in finals],"minimum_mass_within_cap":show(winner) if winner else None,
            "terminal_force_cap":str(cap) if cap is not None else None,"transitions":generated}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError("provide one JSON path")
        with Path(sys.argv[1]).open("rb") as stream:data=stream.read(8193)
        if len(data)>8192:raise ValueError("input exceeds 8 KiB")
        print(json.dumps(solve(json.loads(data)),indent=2))
        return 0
    except (OSError,ValueError,ZeroDivisionError,RecursionError) as e:
        print(f"tetherfront: {e}",file=sys.stderr)
        return 2

if __name__=="__main__":raise SystemExit(main())
