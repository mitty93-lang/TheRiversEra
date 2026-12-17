"""Exact nonanticipative frontier for sustained post-repair reserve floors."""
import json,sys
from itertools import product
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tie_reserve_core import model

def solve(rows,storage_options,outages,restored_floor,grace_by_site,hold_options):
    h=len(rows)
    if not 1<=h<=7 or any(len(r)!=5 or r[4]!=1 for r in rows):raise ValueError("healthy tie baseline required")
    if not 1<=len(outages)<=12 or any(type(s)is not int or type(n)is not int or s<0 or n<1 or s+n>h for s,n in outages):raise ValueError("invalid outage calendar")
    if len(grace_by_site)!=2 or any(type(t)is not int or not 1<=t<=h for t in grace_by_site):raise ValueError("invalid grace")
    if len(restored_floor)!=2 or any(type(x)is not int or not 0<=x<=4 for x in restored_floor):raise ValueError("invalid reserve floor")
    if not 1<=len(hold_options)<=9 or any(len(t)!=2 or any(type(x)is not int or not 1<=x<=h for x in t) for t in hold_options):raise ValueError("invalid holds")
    if any(s+n+max(g+x-1 for g,x in zip(grace_by_site,z))>h for (s,n),z in product(outages,hold_options)):raise ValueError("sustained windows must fit all calendars")
    if len(storage_options)!=2 or any(not 1<=len(s)<=4 for s in storage_options):raise ValueError("invalid menu")
    for s in storage_options:
        if len({a for a,c in s})!=len(s) or any(type(a)is not int or not 0<=a<=4 or type(c)is not int or not 0<=c<=999 for a,c in s):raise ValueError("invalid capacity and price")
    events=[(-1,0),*map(tuple,outages)]
    profiles=[[list(r[:4])+[int(not a<=t<a+n)] for t,r in enumerate(rows)] for a,n in events]
    info=[]
    for t in range(h):
        prefixes=[tuple(map(tuple,g[:t+1])) for g in profiles]
        info.append([prefixes.index(x) for x in prefixes])
    results=[]
    for holds in sorted({tuple(z) for z in hold_options}):
        deadlines=[]
        for a,n in events:
            deadlines.append([tuple(f if a>=0 and a+n+g-1<=t<a+n+g-1+w else 0
                                    for f,g,w in zip(restored_floor,grace_by_site,holds)) for t in range(h)])
        options=[]
        for (a,c),(b,d) in product(*storage_options):
            ans=model([a,b],profiles,info,deadlines)
            if ans is not None:options.append(dict(cost=c+d,capacity=[a,b],peak=ans["peak"],policy=ans))
        front=[]
        for x in sorted(options,key=lambda s:(s["cost"],s["peak"],s["capacity"])):
            if not front or x["peak"]<front[-1]["peak"]:front.append(x)
        results.append(dict(hold_by_site=holds,frontier=front))
    return dict(calendars=events,results=results)

if __name__=="__main__":
    try:
        with open(sys.argv[1],"rb") as f:d=json.loads(f.read(65000))
        if set(d)!={"rows","storage_options","outages","restored_floor","grace_by_site","hold_options"}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**d),sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError) as e:raise SystemExit(str(e))
