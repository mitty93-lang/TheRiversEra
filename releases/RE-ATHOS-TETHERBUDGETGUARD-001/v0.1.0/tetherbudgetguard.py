"""Exact static tether order frontier under a bounded shared point-load budget."""
from fractions import Fraction as F
from math import factorial,prod
from pathlib import Path
import json
import re
import sys

def q(v):
    if type(v) is int and abs(v)<=10**6:return F(v)
    if type(v) is str and re.fullmatch(r"-?[0-9]{1,7}(?:/[1-9][0-9]{0,5}|\.[0-9]{1,6})?",v):return F(v)
    raise ValueError("expected bounded rational")

def orders(chains):
    lens=tuple(map(len,chains))
    def walk(at, path):
        if at==lens:
            yield path
            return
        for i,k in enumerate(at):
            if k<lens[i]:
                yield from walk(at[:i]+(k+1,)+at[i+1:],path+((i,k),))
    return walk((0,)*len(chains),())

def max_perturbation(coefficients, limits, budget):
    allocation=[F(0)]*len(limits)
    for i in sorted(range(len(limits)),key=lambda i:(-coefficients[i],i)):
        use=min(limits[i],budget)
        allocation[i]=use
        budget-=use
        if not budget:break
    return sum(a*b for a,b in zip(allocation,coefficients)),allocation

def evaluate(chain, order, initial, budget):
    rows=[chain[i][j] for i,j in order]
    base_f=initial;base_m=F(0)
    for p,w,mult,_ in rows:
        entered=base_f+p
        base_m+=w*entered
        base_f=mult*entered
    mf=[];ff=[]
    mass_slope=F(0);force_slope=F(1)
    for _,w,mult,_ in reversed(rows):
        mass_slope=w+mult*mass_slope
        force_slope=mult*force_slope
        mf.append(mass_slope);ff.append(force_slope)
    limits=[limit for _,_,_,limit in rows]
    dm,ma=max_perturbation(mf[::-1],limits,budget)
    dt,fa=max_perturbation(ff[::-1],limits,budget)
    return base_f+dt,base_m+dm,order,fa,ma

def solve(inp):
    if not isinstance(inp,dict) or set(inp)!={"initial_force","budget","terminal_force_cap","chains"}:
        raise ValueError("expected initial_force, budget, terminal_force_cap and chains")
    initial,budget=map(q,(inp["initial_force"],inp["budget"]))
    cap=None if inp["terminal_force_cap"] is None else q(inp["terminal_force_cap"])
    if initial<=0 or budget<0 or (cap is not None and cap<=0):
        raise ValueError("invalid force/budget bounds")
    raw=inp["chains"]
    if not isinstance(raw,list) or not 1<=len(raw)<=5:
        raise ValueError("one to five chains required")
    chains=[]
    for chain in raw:
        if not isinstance(chain,list) or not 1<=len(chain)<=10:
            raise ValueError("nonempty bounded chains required")
        row=[]
        for r in chain:
            if not isinstance(r,list) or len(r)!=4:
                raise ValueError("expected acceleration, coefficient, nominal load and perturbation limit")
            g,w,p,u=map(q,r)
            mult=1+g*w
            if w<=0 or min(p,u)<0 or mult<=0:
                raise ValueError("positive coefficients/transfers and nonnegative loads required")
            row.append((p,w,mult,u))
        chains.append(row)
    n=sum(map(len,chains))
    count=factorial(n)//prod(factorial(len(r)) for r in chains)
    if n>10 or count>20_000:raise ValueError("legal order budget exceeded")
    frontier=[];best=None
    for st in sorted(evaluate(chains,o,initial,budget) for o in orders(chains)):
        if best is None or st[1]<best:
            frontier.append(st);best=st[1]
    def show(st):
        f,m,path,fp,mp=st
        return {"worst_terminal_force":str(f),"worst_mass":str(m),
                "order":[[i+1,j+1] for i,j in path],"terminal_force_witness":list(map(str,fp)),
                "mass_witness":list(map(str,mp))}
    winner=min((s for s in frontier if cap is None or s[0]<=cap),
               key=lambda s:(s[1],s[0],s[2]),default=None)
    return {"orders_compared":count,"frontier":list(map(show,frontier)),
            "minimum_worst_mass_within_force_cap":None if winner is None else show(winner)}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError("provide JSON path")
        with Path(sys.argv[1]).open("rb") as f:data=f.read(8193)
        if len(data)>8192:raise ValueError("input exceeds 8 KiB")
        print(json.dumps(solve(json.loads(data)),indent=2))
        return 0
    except (ValueError,OSError,RecursionError) as e:
        print(f"tetherbudgetguard: {e}",file=sys.stderr)
        return 2
if __name__=="__main__":raise SystemExit(main())
