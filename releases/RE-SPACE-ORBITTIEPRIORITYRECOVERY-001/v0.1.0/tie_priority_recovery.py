"""Exact storage and transfer frontiers for two separate post-repair deadlines."""
import json,sys
from itertools import product
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tie_reserve_core import model

def solve(rows,storage_options,outages,restored_floor,deadline_pairs):
    h=len(rows)
    if not 1<=h<=7 or any(len(r)!=5 or r[4]!=1 for r in rows):raise ValueError("healthy tie baseline required")
    if not 1<=len(outages)<=12 or any(type(s)is not int or type(n)is not int or s<0 or n<1 or s+n>h for s,n in outages):raise ValueError("invalid outage calendar")
    if not 1<=len(deadline_pairs)<=9 or any(len(g)!=2 or any(type(t)is not int or not 1<=t<=h for t in g) for g in deadline_pairs):raise ValueError("invalid deadline pair")
    if any(s+n+max(g)>h for (s,n),g in product(outages,deadline_pairs)):raise ValueError("all due events must fit every calendar")
    if len(restored_floor)!=2 or any(type(x)is not int or not 0<=x<=4 for x in restored_floor):raise ValueError("invalid reserve floor")
    if len(storage_options)!=2 or any(not 1<=len(s)<=4 for s in storage_options):raise ValueError("invalid menu")
    for s in storage_options:
        if len({a for a,c in s})!=len(s) or any(type(a)is not int or not 0<=a<=4 or type(c)is not int or not 0<=c<=999 for a,c in s):raise ValueError("invalid capacity and price")
    events=[(-1,0),*map(tuple,outages)]
    G=[[list(r[:4])+[int(not s<=t<s+n)] for t,r in enumerate(rows)] for s,n in events]
    P=[]
    for t in range(h):
        H=[tuple(tuple(r) for r in g[:t+1]) for g in G]
        P.append([H.index(x) for x in H])
    front=[]
    for grace in sorted({tuple(g) for g in deadline_pairs}):
        D=[[(tuple(f if t==s+n+g-1 else 0 for f,g in zip(restored_floor,grace)) if s>=0 else None) for t in range(h)] for s,n in events]
        choices=[]
        for (a,c),(b,d) in product(*storage_options):
            z=model([a,b],G,P,D)
            if z is not None:choices.append(dict(cost=c+d,capacity=[a,b],peak=z["peak"],policy=z))
        F=[]
        for x in sorted(choices,key=lambda r:(r["cost"],r["peak"],r["capacity"])):
            if not F or x["peak"]<F[-1]["peak"]:F.append(x)
        front.append(dict(grace_by_site=grace,frontier=F))
    return dict(calendars=events,results=front)

if __name__=="__main__":
    try:
        with open(sys.argv[1],"rb") as f:d=json.loads(f.read(65000))
        if set(d)!={"rows","storage_options","outages","restored_floor","deadline_pairs"}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**d),sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError) as e:raise SystemExit(str(e))
