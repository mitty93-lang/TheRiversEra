"""Exact finite-horizon power boundary with terminal energy and saturating storage."""
import sys,json
from fractions import Fraction as F
def backward(v,c,t):
    if t>c:return None
    for delta in reversed(v):
        t=max(F(0),t-delta)
        if t>c:return None
    return t

def solve(c):
    keys='segments initial_j capacity_j terminal_j rating_w charge_w discharge_w eta_in eta_out steps_per_w'.split()
    if not isinstance(c,dict) or set(c)!=set(keys):raise ValueError('unexpected fields')
    def num(x):
        if type(x) not in (int,str) or len(str(x))>24:raise ValueError('expected bounded fractions')
        y=F(x)
        if not 0<=y<=10**9:raise ValueError('value outside bounds')
        return y
    initial,cap,target,rating,charge,discharge,ec,ed,grid=map(lambda k:num(c[k]),keys[1:])
    if not (0<ec<=1 and 0<ed<=1 and initial<=cap and target<=cap and grid.denominator==1 and 1<=grid<=1000):raise ValueError('invalid storage, efficiency or grid')
    parts=c['segments']
    if not isinstance(parts,list) or not 1<=len(parts)<=128:raise ValueError('expected 1–128 segments')
    p=[]
    for row in parts:
        if not isinstance(row,list) or len(row)!=2:raise ValueError('expected seconds and generation')
        t,g=map(num,row)
        if t<=0:raise ValueError('time must be positive')
        p.append((t,g))
    def at(i):
        x=F(i)/grid;v=[]
        for t,g in p:
            delta=g-x
            if delta< -discharge:return None
            v.append(t*(min(delta,charge)*ec if delta>=0 else delta/ed))
        return backward(v,cap,target)
    def passes(t):return t is not None and t<=initial
    if not passes(at(0)):return dict(maximum_w=None,zero_load_minimum_initial_j=str(at(0)) if at(0) is not None else None)
    lo,hi=0,int(rating*grid)+1
    while hi-lo>1:
        mid=(lo+hi)//2
        if passes(at(mid)):lo=mid
        else:hi=mid
    q=at(hi) if hi<=int(rating*grid) else None
    return dict(maximum_w=str(F(lo)/grid),minimum_initial_j=str(at(lo)),next_w=str(F(hi)/grid) if hi<=int(rating*grid) else None,next_minimum_initial_j=str(q) if q is not None else None)
if __name__=='__main__':
    try:
        if len(sys.argv)!=2:raise ValueError('provide JSON input')
        with open(sys.argv[1],'rb') as f:d=f.read(32769)
        if len(d)>32768:raise ValueError('input exceeds 32 KiB')
        print(json.dumps(solve(json.loads(d)),indent=2))
    except (ValueError,TypeError,KeyError,OSError,ZeroDivisionError,RecursionError) as e:print(e,file=sys.stderr);sys.exit(2)
