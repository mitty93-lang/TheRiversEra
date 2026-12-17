"""Exact ex-ante signal purchase frontier for a small two-site cyclic flow."""
import json,sys
from itertools import product
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tie_partition import model

def solve(cap,profiles,offers):
    n=len(offers); k=len(profiles); horizon=len(profiles[0])
    if n>7 or not 1<=horizon<=9 or not 2<=k<=5:raise ValueError("invalid dimensions")
    for t,c,labels in offers:
        if type(t)is not int or not 0<=t<horizon or type(c)is not int or not 1<=c<=999 or len(labels)!=k or any(type(x)is not int or not 0<=x<k for x in labels):
            raise ValueError("invalid offer")
    cache={}; frontier=[]
    for cost,ids in sorted((sum(offers[i][1] for i in range(n) if s[i]),tuple(i for i in range(n) if s[i])) for s in product((0,1),repeat=n)):
        parts=[]
        for t in range(horizon):
            sig=[tuple(tuple(r) for r in p[:t+1])+tuple(offers[i][2][j] for i in ids if offers[i][0]<=t) for j,p in enumerate(profiles)]
            parts.append(tuple(sig.index(x) for x in sig))
        key=tuple(parts)
        if key not in cache:cache[key]=model(cap,profiles,parts)["staged"]
        a=cache[key]
        if a is None:continue
        row=dict(cost=cost,peak=a["peak"],offers=ids,policy=a)
        if not frontier or (cost==frontier[-1]["cost"] and row["peak"]<frontier[-1]["peak"]):
            if frontier:frontier.pop()
            frontier.append(row)
        elif row["peak"]<frontier[-1]["peak"]:frontier.append(row)
    return dict(frontier=frontier,portfolios=2**n,distinct_information_schedules=len(cache))

if __name__=="__main__":
    try:
        with open(sys.argv[1],"rb") as f:d=json.loads(f.read(65000))
        if set(d)!={"cap","profiles","offers"}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**d),sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError) as e:raise SystemExit(str(e))
