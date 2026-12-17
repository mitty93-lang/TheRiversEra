"""Cyclic storage information portfolios under one unflagged report substitution."""
import json,sys
from pathlib import Path
from itertools import product
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tie_partition import model

def solve(cap,profiles,offers,fault):
    k=len(profiles);h=len(profiles[0]);n=len(offers)
    if not 2<=k<=4 or not 1<=h<=5 or n>6 or fault not in ("none","erasure","substitution"):raise ValueError("invalid dimensions or fault")
    for t,c,a in offers:
        if type(t)is not int or not 0<=t<h or type(c)is not int or not 1<=c<=999 or len(a)!=k or any(type(x)is not int or not 0<=x<k for x in a):raise ValueError("invalid offer")
    rows=[]
    for cost,buy in sorted((sum(offers[i][1] for i in range(n) if mask[i]),tuple(i for i in range(n) if mask[i])) for mask in product((0,1),repeat=n)):
        events=[]
        for j in range(k):
            events.append((j,-1,-1))
            if fault=="none":continue
            for i in buy:
                a=offers[i][2]
                vals=[-1] if fault=="erasure" else sorted(set(a)-{a[j]})
                events.extend((j,i,v) for v in vals)
        parts=[]
        for t in range(h):
            sig=[tuple(tuple(a) for a in profiles[j][:t+1])+tuple(v if i==edit else offers[i][2][j] for i in buy if offers[i][0]<=t) for j,edit,v in events]
            parts.append([sig.index(a) for a in sig])
        p=model(cap,[profiles[j] for j,i,v in events],parts)["staged"]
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
