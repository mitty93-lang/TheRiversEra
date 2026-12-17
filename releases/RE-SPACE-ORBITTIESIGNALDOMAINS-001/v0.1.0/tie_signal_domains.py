"""Exact cyclic transfer frontiers under correlated observation erasures."""
import json,sys
from pathlib import Path
from itertools import product
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tie_partition import model

def solve(cap,profiles,offers,fault):
    k=len(profiles); h=len(profiles[0]); n=len(offers)
    if not 2<=k<=5 or not 1<=h<=6 or n>5 or fault not in ("none","report","domain"):raise ValueError("invalid dimensions or fault")
    for t,c,d,a in offers:
        if type(t)is not int or not 0<=t<h or type(c)is not int or not 1<=c<=999 or type(d)is not int or not 0<=d<n or len(a)!=k or any(type(x)is not int or not 0<=x<k for x in a):raise ValueError("invalid offer")
    rows=[]
    for cost,buy in sorted((sum(offers[i][1] for i in range(n) if mask[i]),tuple(i for i in range(n) if mask[i])) for mask in product((0,1),repeat=n)):
        masks=[()]
        if fault=="report":masks.extend((i,) for i in buy)
        if fault=="domain":
            for d in sorted({offers[i][2] for i in buy}):masks.append(tuple(i for i in buy if offers[i][2]==d))
        events=[(j,mask) for mask in masks for j in range(k)]
        P=[]
        for t in range(h):
            obs=[tuple(tuple(r) for r in profiles[j][:t+1])+tuple(-1 if i in mask else offers[i][3][j] for i in buy if offers[i][0]<=t) for j,mask in events]
            P.append([obs.index(x) for x in obs])
        p=model(cap,[profiles[j] for j,mask in events],P)["staged"]
        if p is None or (rows and rows[-1]["peak"]<=p["peak"]):continue
        if rows and rows[-1]["cost"]==cost:rows.pop()
        rows.append(dict(cost=cost,peak=p["peak"],offers=buy,policy=p,branches=events))
    return dict(fault=fault,portfolios=2**n,frontier=rows)

if __name__=="__main__":
    try:
        with open(sys.argv[1],"rb") as f:d=json.loads(f.read(65000))
        if set(d)!={"cap","profiles","offers","fault"}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**d),sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError) as e:raise SystemExit(str(e))
