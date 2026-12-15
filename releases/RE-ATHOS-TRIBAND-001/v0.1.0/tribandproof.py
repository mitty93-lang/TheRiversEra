"""Solve a strictly row-diagonally-dominant tridiagonal system in exact rationals."""
from fractions import Fraction as F
import json,re,sys
def n(x):
    if type(x) is int and abs(x)<10**18:return F(x)
    if isinstance(x,str) and len(x)<=24 and re.fullmatch(r'-?[0-9]+(?:/[1-9][0-9]*|\.[0-9]+)?',x):return F(x)
    raise ValueError('expected bounded exact rationals')
def solve(d):
    if not isinstance(d,dict) or set(d)!={'lower','diagonal','upper','rhs'} or any(not isinstance(a,list) for a in d.values()):
        raise ValueError('expected lower, diagonal, upper and rhs arrays')
    M=len(d['diagonal'])
    if not 1<=M<=200 or len(d['rhs'])!=M or any(len(d[k])!=M-1 for k in ('lower','upper')):
        raise ValueError('inconsistent band lengths')
    l,b,u,y=(list(map(n,d[k])) for k in ('lower','diagonal','upper','rhs'))
    margin=min(abs(b[i])-(abs(l[i-1]) if i else 0)-(abs(u[i]) if i<M-1 else 0) for i in range(M))
    if margin<=0:raise ValueError('strict row diagonal dominance required')
    dd=b[:]; r=y[:]
    for i in range(1,M):
        m=l[i-1]/dd[i-1]
        dd[i]-=m*u[i-1];r[i]-=m*r[i-1]
    x=[F(0)]*M
    for i in reversed(range(M)):
        x[i]=(r[i]-(u[i]*x[i+1] if i<M-1 else 0))/dd[i]
    residual=max(abs(b[i]*x[i]+(l[i-1]*x[i-1] if i else 0)+(u[i]*x[i+1] if i<M-1 else 0)-y[i]) for i in range(M))
    return {'solution':list(map(str,x)),'minimum_dominance_margin':str(margin),'max_absolute_residual':str(residual)}
def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: tribandproof.py case.json')
        with open(sys.argv[1],'rb') as f:r=f.read(40001)
        if len(r)>40000:raise ValueError('input too large')
        print(json.dumps(solve(json.loads(r)),sort_keys=True))
    except (OSError,ValueError,RecursionError) as e:
        print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())
