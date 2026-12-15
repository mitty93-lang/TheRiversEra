"""Exact optimum retries through a stationary, positively correlated erasure channel."""
import json,sys
from fractions import Fraction as F

def solve(c):
    if set(c)!={'stationary_erasure','correlation','bell_identity','attempts','horizon'}:
        raise ValueError('unexpected or missing field')
    def pr(k):
        v=c[k]
        if isinstance(v,bool) or not isinstance(v,(str,int)) or len(str(v))>32:raise ValueError('use bounded integer or rational text')
        z=F(v)
        if not 0<=z<=1:raise ValueError('probabilities must lie in [0,1]')
        return z
    p,r,b=map(pr,['stationary_erasure','correlation','bell_identity'])
    n,h=c['attempts'],c['horizon']
    if type(n)!=int or type(h)!=int or not 1<=n<=64 or not 0<=h<=256 or n>h+1:
        raise ValueError('require 1–64 attempts on distinct ticks in a 0–256 tick horizon')
    if n==1:gaps=[]
    else:
        small,large=divmod(h,n-1)
        gaps=[small]*(n-1-large)+[small+1]*large
    e=p
    for k in gaps:e*=p+(1-p)*r**k
    return dict(gaps=gaps,all_erased=str(e),average_fidelity=str((1-e)*(1+2*b)/3+e/2))

def main():
    try:
        if len(sys.argv)!=2:raise ValueError('supply a JSON path')
        with open(sys.argv[1],'rb') as f:raw=f.read(8193)
        if len(raw)>8192:raise ValueError('input exceeds 8 KiB')
        c=json.loads(raw)
        if not isinstance(c,dict):raise ValueError('expected an object')
        print(json.dumps(solve(c),indent=2))
    except (ValueError,ZeroDivisionError,OSError,RecursionError) as e:
        print(str(e),file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())
