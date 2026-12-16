"""Compare single-delivery contingency plans across all recycler outage placements."""
import sys,json,runpy
from pathlib import Path
from dataclasses import replace
from decimal import Decimal as D,InvalidOperation
H=runpy.run_path(str(Path(__file__).with_name('habitat_water.py')))

def solve(c):
    if not isinstance(c,dict) or set(c)!={'config','outage_days','delivery_days','maximum_delivery_L','step_L'}:raise ValueError('unexpected fields')
    def num(x):
        if type(x) not in (int,str) or len(str(x))>18:raise ValueError('expected bounded decimal input')
        y=D(x)
        if not y.is_finite() or not 0<=y<=10**6:raise ValueError('expected finite nonnegative volume')
        return y
    cfg=c['config']
    if not isinstance(cfg,dict) or set(cfg)-{'days','crew','potable_capacity','initial_potable','reserve','waste_capacity','initial_waste','per_crew','capture','yield_fraction','throughput'} or 'days' not in cfg:
        raise ValueError('invalid configuration keys')
    b=H['Config'](**{k:v if k in ('days','crew') else num(v) for k,v in cfg.items()});b.validate()
    n=c['outage_days'];days=c['delivery_days'];cap=num(c['maximum_delivery_L']);step=num(c['step_L'])
    if type(n)!=int or not 1<=n<=b.days<=30 or not isinstance(days,list) or not 1<=len(days)<=b.days or any(type(x)!=int or not 1<=x<=b.days for x in days) or len(set(days))!=len(days) or not D('.001')<=step:
        raise ValueError('invalid horizon, day set or volume step')
    lim=int(cap//step)
    if lim>100000:raise ValueError('delivery grid exceeds 100000 increments')
    out=[]
    for day in sorted(days):
        def failures(tick):
            f=[]
            for s in range(1,b.days-n+2):
                p=replace(b,outages=((s,s+n-1),),deliveries=((day,tick*step),))
                result=H['simulate'](p)['summary']
                if result['first_reserve_breach_day'] is not None or result['first_unserved_day'] is not None:f.append(s)
            return f
        failed=failures(lim)
        if failed:
            out.append(dict(day=day,required_L=None,outages_failing_at_grid_limit=failed));continue
        lo,hi=-1,lim
        while hi-lo>1:
            mid=(lo+hi)//2
            if failures(mid):lo=mid
            else:hi=mid
        out.append(dict(day=day,required_L=str(hi*step),outages_failing_one_step_below=failures(hi-1) if hi else []))
    eligible=[(D(r['required_L']),r['day']) for r in out if r['required_L'] is not None]
    return dict(best_delivery_day=min(eligible)[1] if eligible else None,options=out)
if __name__=='__main__':
    try:
        if len(sys.argv)!=2:raise ValueError('provide JSON path')
        with open(sys.argv[1],'rb') as f:raw=f.read(32769)
        if len(raw)>32768:raise ValueError('input exceeds 32 KiB')
        print(json.dumps(solve(json.loads(raw)),indent=2))
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError,InvalidOperation,RecursionError) as e:print(e,file=sys.stderr);sys.exit(2)
