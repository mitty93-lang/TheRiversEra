"""Exact peak-transfer frontier with visible erasure of up to one bought report."""
import json,sys
from pathlib import Path
from itertools import product
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tie_partition import model

def solve(cap,profiles,offers,loss):
    k=len(profiles);h=len(profiles[0]);n=len(offers)
    if not 2<=k<=5 or not 1<=h<=6 or n>4 or type(loss)is not int or loss not in (0,1):raise ValueError("invalid dimensions or loss tolerance")
    for t,c,a in offers:
        if type(t)is not int or not 0<=t<h or type(c)is not int or not 1<=c<=999 or len(a)!=k or any(type(x)is not int or not 0<=x<k for x in a):raise ValueError("invalid offer")
    rows=[]
    for cost,buy in sorted((sum(offers[i][1] for i in range(n) if mask[i]),tuple(i for i in range(n) if mask[i])) for mask in product((0,1),repeat=n)):
        events=[(j,miss) for miss in ([-1,*buy] if loss else [-1]) for j in range(k)]
        parts=[]
        for t in range(h):
            sig=[tuple(tuple(a) for a in profiles[j][:t+1])+tuple(-1 if i==miss else offers[i][2][j] for i in buy if offers[i][0]<=t) for j,miss in events]
            parts.append([sig.index(a) for a in sig])
        p=model(cap,[profiles[j] for j,i in events],parts)["staged"]
        if p is None or (rows and rows[-1]["peak"]<=p["peak"]):continue
        if rows and rows[-1]["cost"]==cost:rows.pop()
        rows.append(dict(cost=cost,peak=p["peak"],offers=buy,policy=p,branches=events))
    return dict(loss=loss,portfolios=2**n,frontier=rows)

if __name__=="__main__":
    try:
        with open(sys.argv[1],"rb") as f:d=json.loads(f.read(65000))
        if set(d)!={"cap","profiles","offers","loss"}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**d),sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError) as e:raise SystemExit(str(e))
