"""Optimal exact scan ordering for two explicit independent retry policies."""
import argparse,json,re
from fractions import Fraction as F
from pathlib import Path

def rational(x):
    if type(x) is int and 0<=x<=10**6:return F(x)
    if isinstance(x,str) and re.fullmatch(r'[0-9]{1,6}(?:/[1-9][0-9]{0,5}|\.[0-9]{1,6})?',x):return F(x)
    raise ValueError('expected bounded nonnegative rational')
def report(cfg):
    if not isinstance(cfg,dict) or set(cfg)!={'options','retry'}:raise ValueError('expected options and retry')
    mode=cfg['retry'];raw=cfg['options']
    if mode not in ('restart','continue') or not isinstance(raw,list) or not 1<=len(raw)<=32:
        raise ValueError('expected 1–32 options and continue or restart retry')
    options=[];seen=set()
    for row in raw:
        if not isinstance(row,list) or len(row)!=5:raise ValueError('expected [label, probability, dwell_ms, success, retry_ms]')
        name=row[0]
        if not isinstance(name,str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,32}',name) or name in seen:
            raise ValueError('option labels must be unique ASCII identifiers')
        seen.add(name)
        p,d,q,r=map(rational,row[1:])
        if p>1 or d<=0 or q>1:raise ValueError('invalid probability, success or dwell')
        options.append((name,p,d,q,r))
    if sum(p for name,p,d,q,r in options)!=1:raise ValueError('intent probabilities must sum to one')
    unreachable=[name for name,p,d,q,r in options if p and not q]
    if unreachable:return dict(feasible=False,unreachable=unreachable)
    total=sum(d for name,p,d,q,r in options)
    def weight(o):
        _,p,d,q,r=o
        return p/q if mode=='restart' and p else p
    def evaluate(order):
        prefix=0;mean=0;rows=[]
        for name,p,d,q,r in order:
            prefix+=d
            cost=prefix+(1-q)/q*(r+(total if mode=='continue' else prefix)) if q else None
            if p:mean+=p*cost
            rows.append(dict(label=name,first_attempt_ms=str(prefix),expected_ms=None if cost is None else str(cost)))
        return dict(expected_ms=str(mean),order=[r['label'] for r in rows],options=rows)
    return dict(feasible=True,policy=mode,
      optimal=evaluate(sorted(options,key=lambda o:(-weight(o)/o[2],o[0]))),
      frequency_only=evaluate(sorted(options,key=lambda o:(-o[1],o[0]))))
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);a=p.parse_args()
    try:
        with a.input.open('rb') as f:raw=f.read(16385)
        if len(raw)>16384:raise ValueError('input exceeds 16 KiB')
        r=report(json.loads(raw))
    except (ValueError,OSError,RecursionError) as e:p.exit(2,f'scancycle: {e}\n')
    print(json.dumps(r,indent=2))
if __name__=='__main__':main()
