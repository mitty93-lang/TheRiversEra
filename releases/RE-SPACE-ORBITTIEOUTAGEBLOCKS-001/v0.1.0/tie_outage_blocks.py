"""Exact storage and transfer costs under matched downtime and varied fragmentation."""
from pathlib import Path
from itertools import combinations,product
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tie_partition import model

def solve(rows,storage_options,max_down,max_blocks):
    N=len(rows)
    if not 1<=N<=6 or type(max_down)is not int or not 0<=max_down<=N or type(max_blocks)is not int or not 1<=max_blocks<=N:raise ValueError("invalid horizon or budget")
    if len(storage_options)!=2 or any(not 1<=len(s)<=4 for s in storage_options):raise ValueError("invalid storage options")
    for menu in storage_options:
        if len({a for a,c in menu})!=len(menu) or any(type(a)is not int or not 0<=a<=4 or type(c)is not int or not 0<=c<=999 for a,c in menu):raise ValueError("invalid option")
    result=[]
    for B in range(1,max_blocks+1):
        calendars=[tuple(s) for k in range(max_down+1) for s in combinations(range(N),k) if sum(i==0 or t!=s[i-1]+1 for i,t in enumerate(s))<=B]
        g=[[list(r[:4])+[r[4] if t not in s else 0] for t,r in enumerate(rows)] for s in calendars]
        part=[]
        for t in range(N):
            history=[tuple(tuple(a) for a in p[:t+1]) for p in g]
            part.append([history.index(x) for x in history])
        points=[]
        for (a,c),(b,d) in product(*storage_options):
            R=model([a,b],g,part)["staged"]
            if R is not None:points.append(dict(cost=c+d,capacity=[a,b],peak=R["peak"],policy=R))
        F=[]
        for a in sorted(points,key=lambda x:(x["cost"],x["peak"],x["capacity"])):
            if not F or a["peak"]<F[-1]["peak"]:F.append(a)
        result.append(dict(max_blocks=B,calendars=calendars,frontier=F))
    return dict(max_down=max_down,results=result)

if __name__=="__main__":
    try:
        with open(sys.argv[1],"rb") as f:d=json.loads(f.read(65000))
        if set(d)!={"rows","storage_options","max_down","max_blocks"}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**d),sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError) as e:raise SystemExit(str(e))
