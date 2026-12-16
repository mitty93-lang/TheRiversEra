"""Exact yield tail with independence through every proper subset of trials."""
from fractions import Fraction as F
from math import comb
import json,sys
def solve(c):
    if not isinstance(c,dict) or set(c)!={'trials','target','marginal'}:raise ValueError('unexpected fields')
    n,k,x=(c[t] for t in ('trials','target','marginal'))
    if type(n)!=int or type(k)!=int or not 2<=n<=64 or not 1<=k<=n or type(x) not in (str,int) or len(str(x))>20:raise ValueError('invalid trial count or fraction')
    p=F(x)
    if not 0<=p<=1:raise ValueError('probability outside [0,1]')
    q=[p**i*(1-p)**(n-i) for i in range(n+1)]
    lo=-min(q[::2]);hi=min(q[1::2])
    def w(t):
        r=[comb(n,i)*(v+(-1)**i*t) for i,v in enumerate(q)]
        return sum(r[k:]),t,r
    def enc(v):
        a,t,r=v
        return dict(tail=str(a),perturbation=str(t),count_weights=list(map(str,r)))
    a,b=sorted((w(lo),w(hi)))
    return dict(lower=enc(a),upper=enc(b),iid=str(w(F(0))[0]))
if __name__=='__main__':
    try:
        if len(sys.argv)!=2:raise ValueError('provide JSON input')
        with open(sys.argv[1],'rb') as f:d=f.read(4097)
        if len(d)>4096:raise ValueError('file exceeds 4 KiB')
        print(json.dumps(solve(json.loads(d)),indent=2))
    except (TypeError,ValueError,OSError,ZeroDivisionError,RecursionError) as e:print(e,file=sys.stderr);sys.exit(2)
