"""Optimize finite civilian model load schedules with a terminal energy requirement."""
from fractions import Fraction as F
import sys,json

def solve(c):
    fields='segments modes initial_j capacity_j terminal_j charge_w discharge_w eta_in eta_out'.split()
    if not isinstance(c,dict) or set(c)!=set(fields):raise ValueError('unexpected fields')
    def num(x):
        if type(x) not in (int,str) or len(str(x))>20:raise ValueError('expected bounded exact rational')
        u=F(x)
        if not 0<=u<=10**7:raise ValueError('physical input out of range')
        return u
    initial,cap,end,charge,discharge,ec,ed=map(lambda k:num(c[k]),fields[2:])
    if initial>cap or end>cap or not (0<ec<=1 and 0<ed<=1):raise ValueError('invalid storage or efficiency')
    def pairs(k,n):
        x=c[k]
        if not isinstance(x,list) or not 1<=len(x)<=n or any(not isinstance(a,list) or len(a)!=2 for a in x):raise ValueError('invalid '+k)
        return [tuple(map(num,a)) for a in x]
    modes=pairs('modes',8);trace=pairs('segments',40)
    if any(t<=0 for t,_ in trace):raise ValueError('duration must be positive')
    states={initial:(F(0),())}
    for t,g in trace:
        nxt={}
        for j,(load,value) in enumerate(modes):
            net=g-load
            if -net>discharge:continue
            delta=t*(min(charge,net)*ec if net>=0 else net/ed)
            for e,(reward,path) in states.items():
                next_e=min(cap,e+delta)
                if next_e<0:continue
                candidate=(reward+t*value,path+(j,))
                if next_e not in nxt or candidate[0]>nxt[next_e][0] or candidate[0]==nxt[next_e][0] and candidate[1]<nxt[next_e][1]:nxt[next_e]=candidate
                if len(nxt)>4096:raise ValueError('exact reachable energy-state limit exceeded')
        states=nxt
    eligible=[(r,e,path) for e,(r,path) in states.items() if e>=end]
    if not eligible:return dict(feasible=False)
    r,e,path=min(eligible,key=lambda x:(-x[0],-x[1],x[2]))
    return dict(feasible=True,service_score=str(r),terminal_j=str(e),mode_per_segment=list(path))
if __name__=='__main__':
    try:
        if len(sys.argv)!=2:raise ValueError('provide one JSON path')
        with open(sys.argv[1],'rb') as f:raw=f.read(32769)
        if len(raw)>32768:raise ValueError('input exceeds 32 KiB')
        print(json.dumps(solve(json.loads(raw)),indent=2))
    except (ValueError,TypeError,OSError,ZeroDivisionError,RecursionError) as e:print(e,file=sys.stderr);sys.exit(2)
