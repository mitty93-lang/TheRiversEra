"""Show exact rank and independent dependencies of a small rational matrix."""
import argparse
from fractions import Fraction as F
import json
from pathlib import Path


def scalar(x):
    if type(x) not in (int,str) or len(str(x))>40:
        raise ValueError("use integers or quoted fraction/decimal entries")
    return F(x)


def reduced(raw):
    if not isinstance(raw,list) or not 1<=len(raw)<=16 or not isinstance(raw[0],list) or not 1<=len(raw[0])<=16 or any(not isinstance(r,list) or len(r)!=len(raw[0]) for r in raw):
        raise ValueError("expected rectangular matrix, 1–16 rows and columns")
    rows=[[scalar(x) for x in row] for row in raw]
    pivots=[]
    p=0
    for c in range(len(rows[0])):
        if p==len(rows):
            break
        u=next((i for i in range(p,len(rows)) if rows[i][c]),None)
        if u is None:
            continue
        rows[u],rows[p]=rows[p],rows[u]
        pivot=rows[p][c]
        rows[p]=[v/pivot for v in rows[p]]
        for i,row in enumerate(rows):
            if i!=p and row[c]:
                rows[i]=[x-row[c]*y for x,y in zip(row,rows[p])]
        pivots.append(c)
        p+=1
    free=[i for i in range(len(rows[0])) if i not in pivots]
    basis=[]
    for c in free:
        x=[F(0)]*len(rows[0])
        x[c]=F(1)
        for i,p in enumerate(pivots):
            x[p]=-rows[i][c]
        basis.append(list(map(str,x)))
    return {"rank":len(pivots),"nullity":len(free),"pivot_columns_zero_based":pivots,
            "free_columns_zero_based":free,"basis":basis,
            "reduced_row_echelon":[list(map(str,row)) for row in rows]}


def compute(obj):
    if type(obj) is not dict or set(obj)!={"matrix"}:
        raise ValueError("expected matrix")
    return reduced(obj["matrix"])


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("worksheet",type=Path)
    a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:
            b=f.read(16385)
        if len(b)>16384:
            raise ValueError("worksheet exceeds 16 KiB")
        print(json.dumps(compute(json.loads(b.decode("utf-8"))),indent=2,sort_keys=True))
    except (OSError,ValueError,ZeroDivisionError,RecursionError) as e:
        p.exit(2,f"worksheet error: {e}\n")


if __name__=="__main__":
    main()
