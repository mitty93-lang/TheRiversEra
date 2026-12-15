"""Find and certify minimum ideal periodic reservoir capacity from net energy."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import re

def parse(x):
    if type(x) is int and abs(x)<=10**9:
        return x*1000
    if isinstance(x,str) and re.fullmatch(r'-?[0-9]{1,9}(?:\.[0-9]{1,3})?',x):
        return int(Fraction(x)*1000)
    raise ValueError('energy must be an integer Wh or exact decimal string with at most three decimal places')

def solve(cfg):
    if not isinstance(cfg,dict) or set(cfg)!={'net_wh'} or not isinstance(cfg['net_wh'],list) or not 1<=len(cfg['net_wh'])<=512:
        raise ValueError('expected net_wh with 1 to 512 intervals')
    a=list(map(parse,cfg['net_wh']))
    n=len(a)
    net=sum(a)
    if net<0:
        return dict(feasible=False,net_mwh=net,reason='negative net energy per cycle')
    prefix=[0]
    for x in a+a:
        prefix.append(prefix[-1]+x)
    start_need=[]
    witness=(0,0,0)
    for i in range(n):
        lowest=min(range(i,i+n+1),key=prefix.__getitem__)
        deficit=prefix[i]-prefix[lowest]
        start_need.append(deficit)
        if deficit>witness[0]:
            witness=(deficit,i,lowest-i)
    storage=start_need+[start_need[0]]
    curtail=[storage[i]+x-storage[i+1] for i,x in enumerate(a)]
    cap,begin,count=witness
    assert min(curtail)>=0 and sum(curtail)==net and max(storage)==cap
    return dict(feasible=True,net_mwh=net,min_capacity_mwh=cap,
                binding_interval=dict(start=begin,length=count,wraps=begin+count>n),
                boundary_storage_mwh=storage,curtailed_mwh=curtail)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path)
    a=p.parse_args()
    try:
        with a.input.open('rb') as f:
            raw=f.read(16385)
        if len(raw)>16384:
            raise ValueError('schedule file exceeds 16 KiB')
        r=solve(json.loads(raw))
    except (ValueError,OSError,RecursionError) as exc:
        p.exit(2,f'cyclicreserve: {exc}\n')
    print(json.dumps(r,indent=2))

if __name__=='__main__':
    main()
