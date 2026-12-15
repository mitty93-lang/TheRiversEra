"""Exact finite waiting trade-off for a simulated two-link heralding experiment."""
from fractions import Fraction as F
import json,sys

def case(p,q,r,k,s):
    duration=F(1);attempt=p*q;quality=attempt
    for one,missing in ((p*(1-q),q),((1-p)*q,p)):
        for age in range(1,k+1):
            reached=one*(1-missing)**(age-1)
            duration+=reached
            attempt+=reached*missing
            quality+=reached*missing*(1+3*r**age)/4
    return duration,s*attempt,s*quality

def solve(c):
    if not isinstance(c,dict) or set(c)!={'left','right','retention','swap_success','max_wait','target_fidelity'}:raise ValueError('unexpected configuration fields')
    def probability(key):
        x=c[key]
        if type(x) not in (str,int) or len(str(x))>24:raise ValueError('expected bounded exact fractions')
        y=F(x)
        if not 0<=y<=1:raise ValueError('probability outside [0,1]')
        return y
    p,q,r,s,t=map(probability,['left','right','retention','swap_success','target_fidelity']);n=c['max_wait']
    if type(n)!=int or not 0<=n<=64:raise ValueError('max_wait must be an integer in [0,64]')
    paths=[]
    for k in range(n+1):
        ticks,success,weight=case(p,q,r,k,s)
        f=(1+2*weight/success)/3 if success else None
        paths.append((k,success/ticks,f))
    eligible=[(rate,-k) for k,rate,f in paths if f is not None and f>=t]
    return dict(selected_wait=-max(eligible)[1] if eligible else None,frontier=[dict(wait=k,success_per_tick=str(rate),conditional_fidelity=str(f) if f is not None else None) for k,rate,f in paths])
if __name__=='__main__':
    try:
        if len(sys.argv)!=2:raise ValueError('provide JSON path')
        with open(sys.argv[1],'rb') as f:data=f.read(8193)
        if len(data)>8192:raise ValueError('input exceeds 8 KiB')
        print(json.dumps(solve(json.loads(data)),indent=2))
    except (ValueError,TypeError,OSError,ZeroDivisionError,RecursionError) as e:print(e,file=sys.stderr);sys.exit(2)
