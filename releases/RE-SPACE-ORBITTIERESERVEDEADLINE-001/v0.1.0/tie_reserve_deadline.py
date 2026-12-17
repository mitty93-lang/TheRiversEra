"""Exact post-repair reserve deadlines in a cyclic two-site storage model."""
from itertools import product
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tie_reserve_core import model

def solve(rows,storage_options,outages,restored_floor,graces):
    h=len(rows)
    if not 1<=h<=7 or any(len(r)!=5 or r[4]!=1 for r in rows):raise ValueError("healthy baseline tie must be on")
    if not 1<=len(outages)<=12 or any(type(s)is not int or type(d)is not int or s<0 or d<1 for s,d in outages):raise ValueError("invalid outage set")
    if not 1<=len(graces)<=6 or any(type(t)is not int or not 0<=t<=h for t in graces):raise ValueError("invalid grace; use zero only for no floor deadline")
    if any(t and s+d+t>h for t,(s,d) in product(graces,outages)) or any(s+d>h for s,d in outages):raise ValueError("all requested deadlines must fit on every matched calendar")
    if len(restored_floor)!=2 or any(type(x)is not int or not 0<=x<=4 for x in restored_floor):raise ValueError("invalid reserve floor")
    if len(storage_options)!=2 or any(not 1<=len(s)<=4 for s in storage_options):raise ValueError("invalid capacity menu")
    for s in storage_options:
        if len({a for a,c in s})!=len(s) or any(type(a)is not int or not 0<=a<=4 or type(c)is not int or not 0<=c<=999 for a,c in s):raise ValueError("invalid capacity or price")
    events=[(-1,0),*map(tuple,outages)]
    g=[[list(r[:4])+[int(not s<=t<s+d)] for t,r in enumerate(rows)] for s,d in events]
    part=[]
    for t in range(h):
        history=[tuple(tuple(r) for r in p[:t+1]) for p in g]
        part.append([history.index(x) for x in history])
    results=[]
    for grace in sorted(set(graces)):
        D=[[restored_floor if grace and s>=0 and t==s+d+grace-1 else None for t in range(h)] for s,d in events]
        rows1=[]
        for (a,c),(b,d) in product(*storage_options):
            v=model([a,b],g,part,D)
            if v is not None:rows1.append(dict(cost=c+d,capacity=[a,b],peak=v["peak"],policy=v))
        F=[]
        for p in sorted(rows1,key=lambda r:(r["cost"],r["peak"],r["capacity"])):
            if not F or p["peak"]<F[-1]["peak"]:F.append(p)
        results.append(dict(grace=grace,frontier=F))
    return dict(outage_calendars=events,results=results)

if __name__=="__main__":
    try:
        with open(sys.argv[1],"rb") as f:d=json.loads(f.read(65000))
        if set(d)!={"rows","storage_options","outages","restored_floor","graces"}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**d),sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError) as e:raise SystemExit(str(e))
