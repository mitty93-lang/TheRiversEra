"""Count and unrank lexicographic alternating permutations without enumeration."""
import argparse
import json
from pathlib import Path

def counts(n):
    up=[[],[1]]
    for m in range(2,n+1):
        prev=up[-1]
        # Choosing next rank >= r in the reduced set leaves a down-first suffix.
        # Reflecting all ranks turns that suffix into up-first.
        nxt=[0]*m
        for r in range(m-2,-1,-1):
            nxt[r]=nxt[r+1]+prev[m-2-r]
        up.append(nxt)
    return up

def solve(cfg):
    if not isinstance(cfg,dict) or set(cfg)!={'size','direction','index'}:
        raise ValueError('expected size, direction and index')
    n, d, k = cfg['size'], cfg['direction'], cfg['index']
    if type(n) is not int or not 1 <= n <= 128:
        raise ValueError('size must be an integer from 1 to 128')
    if d not in ('up','down') or type(k) is not int:
        raise ValueError('direction must be up or down; index must be an integer')
    table=counts(n)
    up=d=='up'
    first=table[n] if up else table[n][::-1]
    total=sum(first)
    if not 0 <= k < total:
        raise ValueError('index outside zero-based permutation range')
    remaining=list(range(1,n+1))
    out=[]
    original=k
    while remaining:
        size=len(remaining)
        row=table[size] if up else table[size][::-1]
        for i,val in enumerate(remaining):
            if out and ((up and val >= out[-1]) or (not up and val <= out[-1])):
                continue
            if k >= row[i]:
                k-=row[i]
                continue
            out.append(remaining.pop(i))
            up=not up
            break
        else:
            raise AssertionError('inconsistent count table')
    return dict(size=n,direction=d,total=total,index=original,by_first_value=first,permutation=out)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path)
    a=p.parse_args()
    try:
        with a.input.open('rb') as stream:
            raw=stream.read(4097)
        if len(raw)>4096:
            raise ValueError('file exceeds 4096 bytes')
        result=solve(json.loads(raw))
    except (OSError,ValueError,RecursionError) as exc:
        p.exit(2,f'zigzagwitness: {exc}\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    main()
