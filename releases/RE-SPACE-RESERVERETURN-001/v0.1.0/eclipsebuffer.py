"""Exact periodic orbital energy screening for a prescribed generation trace."""
import argparse,json,re
from fractions import Fraction as F
from pathlib import Path

def num(x):
    if type(x) is int and 0<=x<=10**9: return F(x)
    if isinstance(x,str) and re.fullmatch(r'[0-9]{1,9}(?:/[1-9][0-9]{0,5}|\.[0-9]{1,6})?',x): return F(x)
    raise ValueError('expected bounded nonnegative rational')

def dispatch(trace,load,cap,charge,discharge,ec,ed):
    changes=[]
    for t,g in trace:
        net=g-load
        if -net>discharge: return {'feasible':False,'reason':'discharge power'}
        changes.append(t*(min(net,charge)*ec if net>=0 else net/ed))
    if sum(changes)<0: return {'feasible':False,'reason':'cycle energy deficit'}
    tail=changes*2;need=[]
    for i in range(len(trace)):
        total=lowest=0
        for d in tail[i:i+len(trace)]:
            total+=d;lowest=min(total,lowest)
        need.append(-lowest)
    required=max(need)
    if required>cap: return {'feasible':False,'reason':'usable capacity','required_j':required}
    state=need+need[:1]
    rows=[]
    for i,(t,g) in enumerate(trace):
        glob=(g-load)*t
        a,b=state[i:i+2]
        charged=(b-a)/ec if glob>=0 else F(0)
        delivered=-glob if glob<0 else F(0)
        spill=glob-charged if glob>=0 else F(0)
        losses=charged*(1-ec)+delivered*(1/ed-1)
        assert g*t==load*t+spill+losses+b-a
        rows.append(dict(start_j=a,end_j=b,curtailed_j=spill,loss_j=losses))
    return dict(feasible=True,required_j=required,intervals=rows)

def solve(x):
    keys='segments capacity_j reserve_j charge_w discharge_w eta_charge eta_discharge trial_w'.split()
    if not isinstance(x,dict) or set(x)!=set(keys): raise ValueError('expected documented input fields')
    parts=x['segments']
    if not isinstance(parts,list) or not 1<=len(parts)<=96: raise ValueError('expected 1–96 segments')
    trace=[]
    for s in parts:
        if not isinstance(s,list) or len(s)!=2: raise ValueError('expected [seconds,generation_w]')
        t,g=map(num,s)
        if t<=0: raise ValueError('duration must be positive')
        trace.append((t,g))
    cap,reserve,charge,discharge,ec,ed,trial=map(num,[x[k] for k in keys[1:]])
    if cap<reserve or not(0<ec<=1 and 0<ed<=1): raise ValueError('invalid reserve or efficiency')
    def run(w): return dispatch(trace,w,cap-reserve,charge,discharge,ec,ed)
    lo,hi=0,int(max(g for t,g in trace)*1000)+1
    while hi-lo>1:
        mid=(lo+hi)//2
        if run(F(mid,1000))['feasible']: lo=mid
        else: hi=mid
    def encode(v):
        if isinstance(v,F): return str(v)
        raise TypeError(type(v))
    return json.loads(json.dumps(dict(maximum_grid_load_mw=lo,trial=run(trial),
         boundary_at_limit=run(F(lo,1000)),next_grid_point=run(F(hi,1000)),
         reserve_j=reserve,usable_j=cap-reserve),default=encode))

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);a=p.parse_args()
    try:
        with a.input.open('rb') as f: raw=f.read(32001)
        if len(raw)>32000: raise ValueError('file too large')
        r=solve(json.loads(raw))
    except (ValueError,OSError,RecursionError) as e: p.exit(2,f'eclipsebuffer: {e}\n')
    print(json.dumps(r,indent=2))

if __name__=='__main__': main()
