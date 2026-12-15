"""Prove rational envelopes for a polynomial on the closed unit interval."""
import argparse
from fractions import Fraction as F
import json
from math import comb
from pathlib import Path
import re

def rational(x):
    if type(x) is int and abs(x)<10**60:
        return F(x)
    if isinstance(x,str) and len(x)<=60 and re.fullmatch(r'-?[0-9]+(?:/[1-9][0-9]*|\.[0-9]+)?',x):
        return F(x)
    raise ValueError('use integers or quoted exact fractions/decimals')

def bernstein(power):
    n=len(power)-1
    return tuple(sum((power[k]*F(comb(i,k),comb(n,k)) for k in range(i+1)),F(0)) for i in range(n+1))

def bisect(b):
    l,r=[b[0]],[b[-1]]
    while len(b)>1:
        b=tuple((x+y)/2 for x,y in zip(b,b[1:]))
        l.append(b[0])
        r.append(b[-1])
    return tuple(l),tuple(reversed(r))

def certificate(spec, depth):
    if not isinstance(spec,dict) or set(spec)!={'coefficients','tolerance'}:
        raise ValueError('expected coefficients and tolerance')
    raw=spec['coefficients']
    if not isinstance(raw,list) or not 1<=len(raw)<=13:
        raise ValueError('expected 1 to 13 ascending power coefficients')
    c=list(map(rational,raw))
    tol=rational(spec['tolerance'])
    if tol<=0 or not 0<=depth<=12:
        raise ValueError('positive tolerance and depth 0 to 12 required')
    leaves=[(bernstein(c),0)]
    while True:
        lo=min(min(b) for b,_ in leaves)
        hi=max(max(b) for b,_ in leaves)
        witnessed_min=min(min(b[0],b[-1]) for b,_ in leaves)
        witnessed_max=max(max(b[0],b[-1]) for b,_ in leaves)
        qualified=witnessed_min-lo<=tol and hi-witnessed_max<=tol
        if qualified:
            break
        next_leaves=[]
        for b,d in leaves:
            if d<depth and (min(b)<witnessed_min-tol or max(b)>witnessed_max+tol):
                next_leaves.extend((half,d+1) for half in bisect(b))
            else:
                next_leaves.append((b,d))
        if len(next_leaves)==len(leaves):
            break
        leaves=next_leaves
    return {'interval':['0','1'],'min_enclosure':[str(lo),str(witnessed_min)],
            'max_enclosure':[str(witnessed_max),str(hi)],'leaf_count':len(leaves),
            'max_depth_reached':max(d for _,d in leaves),'tolerance':str(tol),
            'tolerance_met':qualified}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('case',type=Path)
    p.add_argument('--depth',type=int,default=10)
    a=p.parse_args()
    try:
        with a.case.open('rb') as f:
            raw=f.read(8193)
        if len(raw)>8192:
            raise ValueError('input exceeds 8192 bytes')
        r=certificate(json.loads(raw),a.depth)
    except (OSError,ValueError,RecursionError) as e:
        p.exit(2,f'bernsteinbounds: {e}\n')
    print(json.dumps(r,indent=2,sort_keys=True))
    return 0 if r['tolerance_met'] else 1
if __name__=='__main__':
    raise SystemExit(main())
