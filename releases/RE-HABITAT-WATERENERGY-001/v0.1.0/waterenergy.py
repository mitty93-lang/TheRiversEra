"""Joint exact finite water-recycling and usable-power budget scheduling."""
import sys,json,runpy
from pathlib import Path
from fractions import Fraction as F
from decimal import Decimal as D,InvalidOperation
from dataclasses import replace
from itertools import combinations
H=runpy.run_path(str(Path(__file__).with_name('habitat_water.py')))
def solve(c):
    fields='water generation_kwh base_kwh recycler_kwh capacity_kwh initial_kwh terminal_kwh charging_efficiency discharging_efficiency'.split()
    if not isinstance(c,dict) or set(c)!=set(fields):raise ValueError('unexpected settings')
    def val(v,cast):
        if type(v) not in (int,str) or len(str(v))>20:raise ValueError('use bounded numeric text')
        return cast(v)
    w=c['water']
    if not isinstance(w,dict) or 'days' not in w or set(w)-{'days','crew','per_crew','potable_capacity','initial_potable','reserve','waste_capacity','initial_waste','capture','yield_fraction','throughput'}:raise ValueError('invalid water model')
    model=H['Config'](**{k:v if k in ('days','crew') else val(v,D) for k,v in w.items()});model.validate()
    n=model.days;p=c['generation_kwh']
    if not 1<=n<=10 or not isinstance(p,list) or len(p)!=n:raise ValueError('invalid finite horizon')
    p=list(map(lambda z:val(z,F),p))
    base,extra,cap,initial,target,ec,ed=map(lambda k:val(c[k],F),fields[2:])
    if min(p+[base,extra,cap,initial,target])<0 or max(p+[base,extra,cap,initial,target])>10**6 or max(initial,target)>cap or not(0<ec<=1 and 0<ed<=1):raise ValueError('invalid energy quantities')
    only_water=only_power=0;best=None
    for k in range(n+1):
        for s in combinations(range(1,n+1),k):
            e=initial;trail=[]
            for j,supply in enumerate(p,1):
                net=supply-base-extra*(j in s)
                e=min(cap,e+(ec*net if net>=0 else net/ed));trail.append(e)
                if e<0:break
            power_ok=len(trail)==n and min(trail)>=0 and e>=target
            q=H['simulate'](replace(model,outages=tuple((j,j) for j in range(1,n+1) if j not in s)))['summary']
            water_ok=q['first_reserve_breach_day'] is None and q['first_unserved_day'] is None
            only_water+=water_ok;only_power+=power_ok
            if power_ok and water_ok:
                cnd=(k,-e,s,trail,q['min_potable_L'])
                if best is None or cnd[:3]<best[:3]:best=cnd
    if best is None:return dict(feasible=False,water_feasible_calendars=only_water,power_feasible_calendars=only_power)
    k,e,s,trail,m=best
    return dict(feasible=True,recycler_on_days=s,terminal_energy_kwh=str(-e),energy_per_day_kwh=list(map(str,trail)),minimum_water_L=str(m))
if __name__=='__main__':
    try:
        if len(sys.argv)!=2:raise ValueError('provide JSON input')
        with open(sys.argv[1],'rb') as f:d=f.read(32769)
        if len(d)>32768:raise ValueError('input exceeds 32 KiB')
        print(json.dumps(solve(json.loads(d)),indent=2))
    except (ValueError,TypeError,OSError,ArithmeticError,InvalidOperation,RecursionError) as e:print(e,file=sys.stderr);sys.exit(2)
