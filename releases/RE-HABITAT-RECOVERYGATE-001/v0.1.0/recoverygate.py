"""Exact grid screening of modeled recycler yield under adverse capture and outage."""
from decimal import Decimal as D,InvalidOperation
from dataclasses import replace
from pathlib import Path
import json,sys,runpy
H=runpy.run_path(str(Path(__file__).with_name('habitat_water.py')))
def solve(c):
    if not isinstance(c,dict) or set(c)!={'config','capture_interval','outage_days','grid_divisions'}:raise ValueError('invalid fields')
    def num(x):
        if type(x) not in (str,int) or len(str(x))>20:raise ValueError('provide bounded decimal quantities')
        n=D(x)
        if not n.is_finite():raise ValueError('nonfinite quantity')
        return n
    o=c['config'];p=c['capture_interval'];n=c['outage_days'];grid=c['grid_divisions']
    if not isinstance(o,dict) or 'days' not in o or set(o)-{'days','crew','per_crew','potable_capacity','initial_potable','reserve','waste_capacity','initial_waste','throughput'}:raise ValueError('invalid model')
    if not isinstance(p,list) or len(p)!=2:raise ValueError('expected two capture endpoints')
    low,high=map(num,p)
    if not 0<=low<=high<=1 or type(n)!=int or type(grid)!=int or grid not in (10,100,1000,10000):raise ValueError('invalid capture interval or grid')
    b=H['Config'](**{k:v if k in ('days','crew') else num(v) for k,v in o.items()});b.validate()
    if not 1<=n<=b.days<=40:raise ValueError('invalid outage or horizon')
    def run(i,capture=low):
        y=D(i)/grid
        out=[]
        for k in range(1,b.days-n+2):
            z=H['simulate'](replace(b,outages=((k,k+n-1),),capture=capture,yield_fraction=y))['summary']
            out.append(dict(start_day=k,reserve_breach=z['first_reserve_breach_day'],unserved=z['first_unserved_day'],minimum_potable_L=str(z['min_potable_L'])))
        return out
    def ok(out):
        return all(k['reserve_breach'] is None and k['unserved'] is None for k in out)
    upper=run(grid)
    if not ok(upper):return dict(feasible=False,upper_limit=upper)
    lo,hi=-1,grid
    while hi-lo>1:
        j=(lo+hi)//2
        if ok(run(j)):hi=j
        else:lo=j
    return dict(feasible=True,minimum_yield=str(D(hi)/grid),at_low_capture=run(hi),at_high_capture=run(hi,high),previous_grid=run(lo) if lo>=0 else None)
if __name__=='__main__':
    try:
        if len(sys.argv)!=2:raise ValueError('provide JSON input')
        with open(sys.argv[1],'rb') as f:d=f.read(32769)
        if len(d)>32768:raise ValueError('input exceeds 32 KiB')
        print(json.dumps(solve(json.loads(d)),indent=2))
    except (ValueError,TypeError,OSError,ArithmeticError,InvalidOperation,RecursionError) as e:print(e,file=sys.stderr);sys.exit(2)
