"""Exact nonanticipative frontier for direction-specific outage groups and fixed-duration reserve promises."""
import json,sys
from itertools import product
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from directional_fault_core import model

def solve(rows,storage_options,outages,restored_floor,grace_by_site,hold_by_site,rating_options,fault_options):
    h=len(rows)
    if not 1<=h<=7 or any(len(r)!=5 or r[4]!=1 for r in rows):raise ValueError("healthy tie baseline required")
    if not 1<=len(outages)<=12 or any(type(s)is not int or type(n)is not int or s<0 or n<1 or s+n>h for s,n in outages):raise ValueError("invalid outage calendar")
    if len(grace_by_site)!=2 or any(type(t)is not int or not 1<=t<=h for t in grace_by_site):raise ValueError("invalid fixed grace")
    if len(restored_floor)!=2 or any(type(x)is not int or not 0<=x<=4 for x in restored_floor):raise ValueError("invalid reserve floor")
    if len(hold_by_site)!=2 or any(type(x)is not int or not 1<=x<=h for x in hold_by_site):raise ValueError("invalid fixed holds")
    if any(s+n+max(g+x-1 for g,x in zip(grace_by_site,hold_by_site))>h for s,n in outages):raise ValueError("sustained windows must fit all calendars")
    if not 1<=len(fault_options)<=8 or any(not 1<=len(x)<=3 or len(set(x))!=len(x) or any(z not in ["forward","reverse","joint"] for z in x) for x in fault_options):raise ValueError("invalid fault classes")
    if len(storage_options)!=2 or any(not 1<=len(s)<=4 for s in storage_options):raise ValueError("invalid menu")
    for s in storage_options:
        if len({a for a,c in s})!=len(s) or any(type(a)is not int or not 0<=a<=4 or type(c)is not int or not 0<=c<=999 for a,c in s):raise ValueError("invalid capacity and price")
    if len(rating_options)!=2 or any(not 1<=len(w)<=5 or len(set(w))!=len(w) or any(type(x)is not int or not 0<=x<=8 for x in w) for w in rating_options):raise ValueError("invalid direction rating menus")
    results=[]
    for faults in fault_options:
        events=[(-1,0,"healthy")]+[(a,n,z) for a,n in outages for z in faults]
        profiles=[[list(r[:4])+[int(not a<=t<a+n or z=="reverse"),
                                int(not a<=t<a+n or z=="forward")] for t,r in enumerate(rows)] for a,n,z in events]
        info=[]
        for t in range(h):
            prefixes=[tuple(map(tuple,g[:t+1])) for g in profiles]
            info.append([prefixes.index(x) for x in prefixes])
        grace=grace_by_site
        deadlines=[]
        for a,n,_ in events:
            deadlines.append([tuple(f if a>=0 and a+n+g-1<=t<a+n+g-1+w else 0
                                    for f,g,w in zip(restored_floor,grace,hold_by_site)) for t in range(h)])
        options=[]
        for ((a,c),(b,d)),(pos,neg) in product(product(*storage_options),product(*rating_options)):
            ans=model([a,b],profiles,info,deadlines,(pos,neg))
            if ans is not None:options.append(dict(cost=c+d,capacity=[a,b],ratings=[pos,neg],policy=ans))
        def objective(x):return (x["cost"],*x["ratings"])
        front=[]
        for x in sorted(options,key=lambda s:(objective(s),s["capacity"])):
            q=objective(x)
            if not any(all(a<=b for a,b in zip(objective(y),q)) for y in front):front.append(x)
        results.append(dict(faults=faults,scenarios=events,frontier=front))
    return dict(grace_by_site=grace_by_site,results=results)

if __name__=="__main__":
    try:
        with open(sys.argv[1],"rb") as f:d=json.loads(f.read(65000))
        if set(d)!={"rows","storage_options","outages","restored_floor","grace_by_site","hold_by_site","rating_options","fault_options"}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**d),sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError) as e:raise SystemExit(str(e))
