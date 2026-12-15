"""Sweep every start of a recovery outage and report the smallest initial potable fill."""
import json,runpy,sys
from pathlib import Path
from dataclasses import replace
from decimal import Decimal as D, InvalidOperation
H=runpy.run_path(str(Path(__file__).with_name('habitat_water.py')))

def solve(c):
    if not isinstance(c,dict) or set(c)!={'configuration','outage_days','fill_step_L'}:raise ValueError('required configuration, outage_days, fill_step_L')
    cfg=c['configuration']
    if not isinstance(cfg,dict) or not {'days','potable_capacity'}<=set(cfg) or set(cfg)-{'days','crew','potable_capacity','reserve','waste_capacity','initial_waste','per_crew','capture','yield_fraction','throughput','deliveries'}:raise ValueError('invalid configuration fields')
    def num(x):
        if type(x) not in (int,str) or len(str(x))>20:raise ValueError('expected bounded decimals')
        v=D(x)
        if not v.is_finite():raise ValueError('expected finite decimals')
        return v
    days=cfg['days'];n=c['outage_days'];step=num(c['fill_step_L'])
    if type(days)!=int or type(n)!=int or not 1<=n<=days<=90 or not D('.001')<=step<=D('1000000'):raise ValueError('invalid days/outage/step')
    base=H['Config'](**{k:v if k in ('days','crew') else tuple((x,num(y)) for x,y in v) if k=='deliveries' else num(v) for k,v in cfg.items()},initial_potable=D(0))
    base.validate()
    max_tick=int(base.potable_capacity//step)
    if max_tick>1000000:raise ValueError('fill grid exceeds one million ticks')
    scenarios=[]
    for start in range(1,days-n+2):
        cc=replace(base,outages=((start,start+n-1),))
        def run(fill):
            s=H['simulate'](replace(cc,initial_potable=fill))['summary']
            return s['first_reserve_breach_day'] is None and s['first_unserved_day'] is None,s
        ok,_=run(step*max_tick)
        if not ok:
            scenarios.append(dict(start=start,min_initial_fill_L=None,capacity_case=run(base.potable_capacity)[1]))
            continue
        lo,hi=-1,max_tick
        while lo+1<hi:
            j=(lo+hi)//2
            if run(step*j)[0]:hi=j
            else:lo=j
        scenarios.append(dict(start=start,min_initial_fill_L=step*hi,exact_result=run(step*hi)[1],previous_grid_fails=hi>0 and not run(step*(hi-1))[0]))
    values=[s['min_initial_fill_L'] for s in scenarios]
    return dict(robust_grid_fill_L=max(values) if all(v is not None for v in values) else None,scenarios=scenarios)

if __name__=='__main__':
    try:
        if len(sys.argv)!=2:raise ValueError('supply one JSON input')
        with open(sys.argv[1],'rb') as f:data=f.read(32769)
        if len(data)>32768:raise ValueError('input exceeds 32 KiB')
        print(json.dumps(solve(json.loads(data)),indent=2,default=str))
    except (ValueError,OSError,TypeError,InvalidOperation,ArithmeticError,RecursionError) as e:print(e,file=sys.stderr);sys.exit(2)
