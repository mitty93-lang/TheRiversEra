"""Count labeled set partitions by number of blocks under allowed block sizes."""
import argparse
import json
from math import comb
from pathlib import Path

def analyze(cfg):
    if not isinstance(cfg,dict) or set(cfg)!={'items','allowed_sizes'}:
        raise ValueError('expected items and allowed_sizes')
    n, sizes = cfg['items'],cfg['allowed_sizes']
    if type(n) is not int or not 0<=n<=128:
        raise ValueError('items must be an integer from 0 to 128')
    if (not isinstance(sizes,list) or len(sizes)>128 or
        any(type(s) is not int or not 1<=s<=128 for s in sizes)):
        raise ValueError('allowed sizes must be integers from 1 to 128')
    if len(set(sizes))!=len(sizes):
        raise ValueError('allowed sizes cannot repeat')
    sizes=sorted(sizes)
    if n==0:
        return dict(items=0,allowed_sizes=sizes,total=1,by_blocks=[1])
    table=[[1]]
    for m in range(1,n+1):
        row=[0]*(m+1)
        for k in sizes:
            if k>m:
                break
            choose=comb(m-1,k-1)
            for j, count in enumerate(table[m-k],1):
                row[j]+=choose*count
        table.append(row)
    return dict(items=n,allowed_sizes=sizes,total=sum(table[-1]),by_blocks=table[-1])

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path)
    a=p.parse_args()
    try:
        with a.input.open('rb') as stream:
            raw=stream.read(4097)
        if len(raw)>4096:
            raise ValueError('file exceeds 4096 bytes')
        r=analyze(json.loads(raw))
    except (OSError,ValueError,RecursionError) as exc:
        p.exit(2,f'blockwitness: {exc}\n')
    print(json.dumps(r,indent=2))

if __name__=='__main__':
    main()
