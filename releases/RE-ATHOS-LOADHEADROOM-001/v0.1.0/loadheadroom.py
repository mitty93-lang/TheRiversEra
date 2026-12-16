"""Exact admissible shared load budget under simultaneous static tether caps."""
import json
from fractions import Fraction as F
from math import factorial, prod
from pathlib import Path
import re
import sys

LIMIT = 20000


def scalar(value):
    if type(value) not in (int, str) or not re.fullmatch(r"-?[0-9]{1,7}(?:/[1-9][0-9]{0,5}|\.[0-9]{1,6})?", str(value)):
        raise ValueError("expected bounded rational")
    return F(value)


def interleavings(chains):
    lengths = tuple(map(len, chains))
    def visit(state, order):
        if state == lengths:
            yield order
        for chain, offset in enumerate(state):
            if offset < lengths[chain]:
                yield from visit(state[:chain] + (offset+1,) + state[chain+1:], order+((chain,offset),))
    return visit((0,)*len(chains), ())


def ceiling(slack, slope_and_limit):
    """Invert the sorted piecewise-linear worst-case response."""
    budget = F(0)
    for slope, limit in sorted(slope_and_limit, reverse=True):
        increase = slope * limit
        if increase > slack:
            return budget + slack / slope
        slack -= increase
        budget += limit
    return budget


def response(budget, slope_and_limit):
    increment = F(0)
    for slope, limit in sorted(slope_and_limit, reverse=True):
        amount = min(budget, limit)
        increment += slope * amount
        budget -= amount
    return increment


def scan(inp):
    expected = {"initial_force","terminal_force_cap","mass_cap","chains"}
    if not isinstance(inp,dict) or set(inp) != expected:
        raise ValueError("expected initial_force, terminal_force_cap, mass_cap and chains")
    initial, force_cap, mass_cap = (scalar(inp[k]) for k in ("initial_force","terminal_force_cap","mass_cap"))
    if min(initial,force_cap,mass_cap) <= 0:
        raise ValueError("initial force and caps must be positive")
    raw=inp["chains"]
    if not isinstance(raw,list) or not 1 <= len(raw) <= 5:
        raise ValueError("one to five chains required")
    chains=[]
    for src in raw:
        if not isinstance(src,list) or not 1 <= len(src) <= 10:
            raise ValueError("nonempty bounded chains required")
        chain=[]
        for row in src:
            if not isinstance(row,list) or len(row)!=4:
                raise ValueError("segment requires [g,w,p,u]")
            g,w,p,u=map(scalar,row)
            if w<=0 or 1+g*w<=0 or p<0 or u<0:
                raise ValueError("invalid mass coefficient, transfer or load")
            chain.append((w,1+g*w,p,u))
        chains.append(chain)
    n=sum(map(len,chains))
    count=factorial(n)//prod(factorial(len(row)) for row in chains)
    if n>10 or count>LIMIT:
        raise ValueError("legal order budget exceeded")
    total=sum(r[3] for c in chains for r in c)
    results=[]
    for order in interleavings(chains):
        rows=[chains[i][j] for i,j in order]
        force,mass=initial,F(0)
        for w,m,p,u in rows:
            force+=p
            mass+=w*force
            force*=m
        if force>force_cap or mass>mass_cap:
            continue
        df,dm=F(1),F(0)
        fc,mc=[],[]
        for w,m,_,u in reversed(rows):
            df*=m
            dm=w+m*dm
            fc.append((df,u))
            mc.append((dm,u))
        f=ceiling(force_cap-force,fc)
        y=ceiling(mass_cap-mass,mc)
        b=min(f,y)
        risks=(force+response(b,fc),mass+response(b,mc))
        results.append((b,force,mass,order,f,y,risks))
    if not results:
        return {"orders_compared":count,"nominally_admissible_orders":0,"total_load_capacity":str(total),"optimum":None}
    b,force,mass,order,f,y,risks=min(results,key=lambda k:(-k[0],k[2],k[1],k[3]))
    return {"orders_compared":count,"nominally_admissible_orders":len(results),"total_load_capacity":str(total),
            "optimum":{"max_shared_budget":str(b),"force_cap_budget":str(f),"mass_cap_budget":str(y),
                       "order":[[i+1,j+1] for i,j in order],"worst_force_at_budget":str(risks[0]),
                       "worst_mass_at_budget":str(risks[1]),
                       "limiting_factors":(["force_cap"] if f==b and b<total else [])+
                           (["mass_cap"] if y==b and b<total else [])+(["per_segment_limits"] if b==total else [])}}


def main():
    try:
        if len(sys.argv)!=2:raise ValueError("provide JSON path")
        with Path(sys.argv[1]).open("rb") as f: raw=f.read(8193)
        if len(raw)>8192: raise ValueError("input exceeds 8 KiB")
        print(json.dumps(scan(json.loads(raw)),indent=2))
        return 0
    except (ValueError,OSError,RecursionError) as e:
        print(f"loadheadroom: {e}",file=sys.stderr)
        return 2
if __name__=="__main__":raise SystemExit(main())
