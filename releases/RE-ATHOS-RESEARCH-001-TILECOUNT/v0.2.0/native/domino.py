"""Count ways to place dominoes on a small rectangular puzzle board."""
import argparse
from collections import Counter
from functools import lru_cache
import json
from pathlib import Path


def parse(d):
    if not isinstance(d,dict) or set(d)!={"board"}:
        raise ValueError("expected board")
    a=d["board"]
    if not isinstance(a,list) or not 1<=len(a)<=64 or any(not isinstance(row,str) for row in a):
        raise ValueError("expected one to 64 text rows")
    w=len(a[0])
    if not 1<=w<=64 or min(w,len(a))>8 or any(len(r)!=w or set(r)-{".","#"} for r in a):
        raise ValueError("rectangular . and # board; shortest side 1–8, longest side <=64")
    return a


def solve(d):
    a=parse(d)
    h,w=len(a),len(a[0])
    empty=sum(row.count(".") for row in a)
    if w>h:
        a=["".join(a[y][x] for y in range(h)) for x in range(w)]
    H,W=len(a),len(a[0])
    full=(1<<W)-1
    blocked=[sum(1<<x for x,c in enumerate(row) if c=="#") for row in a]

    @lru_cache(maxsize=32768)
    def transitions(occupied,below):
        results=Counter()
        def extend(used,down):
            if used==full:
                results[down]+=1
                return
            p=(~used & full)&-(~used & full)
            if p<<1<=full and not (used & (p<<1)):
                extend(used|p|(p<<1),down)
            if not (below&p):
                extend(used|p,down|p)
        extend(occupied,0)
        return tuple(results.items())

    states={0:1}
    for i,b in enumerate(blocked):
        new=Counter()
        below=blocked[i+1] if i+1<H else full
        for incoming,ways in states.items():
            if incoming&b:
                continue
            for down,n in transitions(incoming|b,below):
                new[down]+=ways*n
        states=new
    return {"rows":h,"columns":w,"open_cells":empty,
            "complete_tilings":str(states.get(0,0))}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("worksheet",type=Path)
    a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:
            b=f.read(8193)
        if len(b)>8192:
            raise ValueError("worksheet exceeds 8 KiB")
        print(json.dumps(solve(json.loads(b.decode("utf-8"))),indent=2,sort_keys=True))
    except (OSError,ValueError,RecursionError) as e:
        p.exit(2,f"puzzle error: {e}\n")


if __name__=="__main__":
    main()
