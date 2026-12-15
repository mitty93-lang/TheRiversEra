"""Rank one- or two-resistor combinations from a passive bench inventory."""
import argparse
from fractions import Fraction as F
import json
from pathlib import Path
import re

def number(x):
    if type(x) is int and abs(x)<10**24: return F(x)
    if isinstance(x,str) and len(x)<=48 and re.fullmatch(r'-?[0-9]+(?:/[1-9][0-9]*|\.[0-9]+)?',x):return F(x)
    raise ValueError('expected exact integer, quoted decimal, or quoted fraction')

def eq(a,b,kind):
    return a+b if kind=='series' else a*b/(a+b)

def solve(spec, limit=5):
    if not isinstance(spec,dict) or set(spec)!={'target_ohms','budget_pct','parts'}:
        raise ValueError('expected target_ohms, budget_pct and parts')
    if not 1<=limit<=25: raise ValueError('limit 1 to 25 required')
    target,budget=map(number,(spec['target_ohms'],spec['budget_pct']))
    if target<=0 or not 0<=budget<=1000: raise ValueError('positive target and budget 0 to 1000 required')
    stock=spec['parts']
    if not isinstance(stock,list) or not 1<=len(stock)<=128: raise ValueError('expected 1 to 128 part lots')
    seen=set()
    lot=[]
    for p in stock:
        if not isinstance(p,dict) or set(p)!={'id','ohms','tolerance_pct','count'}:
            raise ValueError('each part requires id, ohms, tolerance_pct and count')
        ident,count=p['id'],p['count']
        if (not isinstance(ident,str) or not re.fullmatch(r'[A-Za-z0-9_.-]{1,48}',ident)
                or ident in seen or type(count) is not int or not 0<=count<=1000000):
            raise ValueError('invalid or duplicate part ID, or count out of range')
        seen.add(ident)
        r,t=map(number,(p['ohms'],p['tolerance_pct']))
        if r<=0 or not 0<=t<100:raise ValueError('positive ohms and tolerance from 0 to below 100 required')
        if count: lot.append((ident,count,(r,r*(1-t/100),r*(1+t/100))))
    lot.sort()
    ranks=[]
    def add(kind,ids,r,lo,hi):
        worst=100*max(abs(lo-target),abs(hi-target))/target
        row={'topology':kind,'part_ids':ids,'nominal_ohms':str(r),'min_ohms':str(lo),
             'max_ohms':str(hi),'worst_error_pct':str(worst),'meets_budget':worst<=budget}
        ranks.append(((worst,len(ids),abs(r-target),kind,ids),row))
    for i,(name,qty,values) in enumerate(lot):
        add('single',[name],*values)
        for j in range(i,len(lot)):
            if i==j and qty<2:continue
            other,_,v=lot[j]
            for kind in ('series','parallel'):
                add(kind,[name,other],*(eq(x,y,kind) for x,y in zip(values,v)))
    ranks.sort(key=lambda p:p[0])
    return {'target_ohms':str(target),'budget_pct':str(budget),'candidates_checked':len(ranks),
            'within_budget':sum(p[1]['meets_budget'] for p in ranks),
            'recommendations':[row for _,row in ranks[:limit]]}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('inventory',type=Path)
    p.add_argument('--limit',type=int,default=5)
    a=p.parse_args()
    try:
        with a.inventory.open('rb') as f:
            raw=f.read(131073)
        if len(raw)>131072: raise ValueError('inventory exceeds 131072 bytes')
        result=solve(json.loads(raw),a.limit)
    except (OSError,ValueError,RecursionError) as e:
        p.exit(2,f'resistorbin: {e}\n')
    print(json.dumps(result,indent=2,sort_keys=True))
    return 0 if result['within_budget'] else 1
if __name__=='__main__':
    raise SystemExit(main())
