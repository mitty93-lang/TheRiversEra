"""Compute exact minimum starting and total potable tank volumes for a scenario."""
from fractions import Fraction as F
import sys,json

def solve(c):
    if not isinstance(c,dict) or set(c)!={'reserve','days'} or not isinstance(c['days'],list) or not 1<=len(c['days'])<=365:
        raise ValueError('supply reserve and 1–365 days')
    def qty(v):
        if type(v) not in (int,str) or len(str(v))>20:raise ValueError('use bounded nonnegative rational liters')
        v=F(v)
        if not 0<=v<=10**6:raise ValueError('liters outside 0–1,000,000')
        return v
    reserve=qty(c['reserve'])
    days=[]
    for row in c['days']:
        if not isinstance(row,list) or len(row)!=2:raise ValueError('each day needs available input and demand')
        days.append(tuple(map(qty,row)))
    y=reserve; cap=reserve; reversed_targets=[]
    for incoming,demand in reversed(days):
        required_before_demand=y+demand
        cap=max(cap,required_before_demand)
        reversed_targets.append(required_before_demand)
        y=max(reserve,required_before_demand-incoming)
    starting=max(y,reserve)
    water=starting; trace=[]
    for (incoming,demand),target in zip(days,reversed(reversed_targets)):
        before=min(cap,water+incoming)
        assert before>=target
        water=before-demand
        trace.append(water)
    return dict(minimum_capacity_l=str(cap),minimum_starting_fill_l=str(starting),end_day_volumes_l=list(map(str,trace)))

if __name__=='__main__':
    try:
        if len(sys.argv)!=2:raise ValueError('supply a JSON path')
        with open(sys.argv[1],'rb') as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError('input exceeds 64 KiB')
        print(json.dumps(solve(json.loads(raw)),indent=2))
    except (ValueError,OSError,ZeroDivisionError,RecursionError) as e:print(e,file=sys.stderr);sys.exit(2)
