"""Exact discrete periodic reserve and purchased-energy tariff frontier."""
import argparse,json
from pathlib import Path
def count(x,cap):
    if type(x) is not int or not 0<=x<=cap:raise ValueError('Expected bounded nonnegative integer')
    return x
def solve(phases,capacity):
    c=count(capacity,40)
    if not isinstance(phases,list) or not 1<=len(phases)<=48:raise ValueError('Expected one to 48 phases')
    p=[]
    for r in phases:
        if type(r) is not dict or set(r)!={'need','solar','purchase_limit','unit_price'}:raise ValueError('Unknown phase fields')
        p.append(tuple(count(r[k],10000) for k in ('need','solar','purchase_limit','unit_price')))
    best=None
    for init in range(c+1):
        prev={init:(0,0,())}
        for need,solar,limit,price in p:
            nxt={}
            for old,(cost,bought,path) in prev.items():
                for end in range(c+1):
                    received=need+end-old
                    buy=max(0,received-solar)
                    if received<0 or buy>limit:continue
                    x=(cost+buy*price,bought+buy,path+((old,end,buy,received-buy),))
                    if end not in nxt or x<nxt[end]:nxt[end]=x
            prev=nxt
        if init in prev and (best is None or prev[init]<best):best=prev[init]
    if best is None:return dict(status='infeasible',capacity=c)
    price,energy,path=best
    return dict(status='minimum',capacity=c,cost=price,purchased=energy,
        phases=[dict(start=a,end=b,buy=d,solar_used=e) for a,b,d,e in path])
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('file',type=Path)
    a=p.parse_args(); obj=json.loads(a.file.read_text())
    if set(obj)!={'phases','capacity'}:p.error('unknown top-level fields')
    print(json.dumps(solve(obj['phases'],obj['capacity']),indent=2,sort_keys=True))
if __name__=='__main__':main()
