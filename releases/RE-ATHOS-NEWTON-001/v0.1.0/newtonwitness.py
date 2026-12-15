"""Report exact interpolants and leave-one-out residuals for rational samples."""
import argparse
from fractions import Fraction as F
import json
from math import prod
from pathlib import Path
import re

def rational(x):
    if type(x) is int and abs(x) <= 10**12:
        return F(x)
    if not isinstance(x, str) or not re.fullmatch(r'-?[0-9]{1,12}(?:/[1-9][0-9]{0,11})?', x):
        raise ValueError('data must be bounded integers or rational strings')
    return F(x)

def report(cfg):
    if not isinstance(cfg, dict) or set(cfg) != {'samples','queries'}:
        raise ValueError('expected samples and queries')
    samples, queries = cfg['samples'], cfg['queries']
    if not isinstance(samples, list) or not 2 <= len(samples) <= 32:
        raise ValueError('supply 2–32 samples')
    if not isinstance(queries, list) or not 1 <= len(queries) <= 64:
        raise ValueError('supply 1–64 queries')
    if any(not isinstance(p,list) or len(p)!=2 for p in samples):
        raise ValueError('each sample must be an [x,y] pair')
    pts = [(rational(x),rational(y)) for x,y in samples]
    xs, ys = zip(*pts)
    if len(set(xs)) != len(xs):
        raise ValueError('distinct sample x values are required')
    coeff = list(ys)
    for level in range(1,len(xs)):
        for i in range(len(xs)-1, level-1,-1):
            coeff[i] = (coeff[i]-coeff[i-1])/(xs[i]-xs[i-level])
    def evaluate(x):
        value = coeff[-1]
        for i in range(len(xs)-2,-1,-1):
            value = value*(x-xs[i])+coeff[i]
        return value
    def query(x):
        relation = 'sample' if x in xs else ('outside' if x < min(xs) or x > max(xs) else 'inside')
        return dict(x=str(x),value=str(evaluate(x)),relation=relation)
    loo = [coeff[-1]*prod(x-other for other in xs if x != other) for x in xs]
    degree = max((i for i,c in enumerate(coeff) if c),default=0)
    return dict(anchor_order=list(map(str,xs)),coefficients=list(map(str,coeff)),degree=degree,
                queries=[query(rational(x)) for x in queries],
                leave_one_out=[dict(x=str(x),predicted=str(y-d),observed_minus_predicted=str(d))
                               for x,y,d in zip(xs,ys,loo)])

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path)
    args=p.parse_args()
    try:
        with args.input.open('rb') as stream:
            raw=stream.read(32001)
        if len(raw)>32000:
            raise ValueError('file exceeds 32,000 bytes')
        result=report(json.loads(raw))
    except (ValueError,OSError,RecursionError) as exc:
        p.exit(2,f'newtonwitness: {exc}\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    main()
