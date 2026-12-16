"""Sharp finite HabitatWater risk under exchangeable outage placement."""
import sys,json,runpy
from pathlib import Path
from itertools import combinations
from fractions import Fraction as F
from math import comb
from dataclasses import replace
from decimal import Decimal as D
def interval(r,mean):
    n=len(r)-1
    v=[]
    if mean.denominator==1:v.append((r[int(mean)],int(mean),int(mean),F(0)))
    for a,b in combinations(range(n+1),2):
        if a<=mean<=b:
            w=(mean-a)/(b-a);v.append(((1-w)*r[a]+w*r[b],a,b,w))
    return min(v),max(v)
H=runpy.run_path(str(Path(__file__).with_name('habitat_water.py')))
def solve(c):
    if not isinstance(c,dict) or set(c)!={'config','mean_missed_days'}:raise ValueError('expected config and mean missed days')
    if not isinstance(c['config'],dict):raise ValueError('invalid config')
    n=c['config'].get('days');v=c['mean_missed_days']
    if type(n)!=int or not 1<=n<=10 or type(v) not in (int,str) or len(str(v))>20:raise ValueError('invalid horizon or mean')
    m=F(v)
    if not 0<=m<=n:raise ValueError('mean outside horizon')
    o=c['config']
    if set(o)-{'days','crew','per_crew','potable_capacity','initial_potable','reserve','waste_capacity','initial_waste','capture','yield_fraction','throughput'}:
        raise ValueError('invalid model configuration')
    def numeric(v):
        if type(v) not in (int,str) or len(str(v))>20:raise ValueError('expected bounded decimal quantities')
        return D(v)
    model=H['Config'](**{k:v if k in ('days','crew') else numeric(v) for k,v in o.items()});model.validate()
    def failed(S):
        b=replace(model,outages=tuple((i,i) for i in S))
        q=H['simulate'](b)['summary']
        return q['first_unserved_day'] is not None or q['first_reserve_breach_day'] is not None
    failed_count=[sum(failed(S) for S in combinations(range(1,n+1),k)) for k in range(n+1)]
    r=[F(w,comb(n,k)) for k,w in enumerate(failed_count)]
    lo,hi=interval(r,m)
    def enc(x):
        v,i,j,p=x
        return dict(risk=str(v),count_a=i,count_b=j,probability_b=str(p))
    return dict(risk_by_outage_count=list(map(str,r)),lower=enc(lo),upper=enc(hi))
if __name__=='__main__':
    try:
        if len(sys.argv)!=2:raise ValueError('provide JSON path')
        with open(sys.argv[1],'rb') as f:d=f.read(32769)
        if len(d)>32768:raise ValueError('input exceeds 32 KiB')
        print(json.dumps(solve(json.loads(d)),indent=2))
    except (ValueError,TypeError,OSError,ArithmeticError,RecursionError) as e:print(e,file=sys.stderr);sys.exit(2)
