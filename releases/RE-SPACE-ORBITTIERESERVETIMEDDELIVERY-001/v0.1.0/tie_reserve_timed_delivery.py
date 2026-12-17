"""Exact nonanticipative frontier for timing of directional delivered-energy loss under fixed reserve promises."""
import json,sys
from fractions import Fraction as F
from itertools import product
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from timed_delivery_core import model

def solve(rows,storage_options,outages,restored_floor,grace_options,hold_by_site,rating_options,loss_efficiency,loss_sets):
    h=len(rows)
    if not 1<=h<=7 or any(len(r)!=5 or r[4]!=1 for r in rows):raise ValueError("healthy tie baseline required")
    if not 1<=len(outages)<=12 or any(type(s)is not int or type(n)is not int or s<0 or n<1 or s+n>h for s,n in outages):raise ValueError("invalid outage calendar")
    if not 1<=len(grace_options)<=9 or any(len(g)!=2 or any(type(t)is not int or not 1<=t<=h for t in g) for g in grace_options):raise ValueError("invalid grace menu")
    if len(restored_floor)!=2 or any(type(x)is not int or not 0<=x<=4 for x in restored_floor):raise ValueError("invalid reserve floor")
    if len(hold_by_site)!=2 or any(type(x)is not int or not 1<=x<=h for x in hold_by_site):raise ValueError("invalid fixed holds")
    if any(s+n+max(g+x-1 for g,x in zip(z,hold_by_site))>h for (s,n),z in product(outages,grace_options)):raise ValueError("sustained windows must fit all calendars")
    if len(storage_options)!=2 or any(not 1<=len(s)<=4 for s in storage_options):raise ValueError("invalid menu")
    for s in storage_options:
        if len({a for a,c in s})!=len(s) or any(type(a)is not int or not 0<=a<=4 or type(c)is not int or not 0<=c<=999 for a,c in s):raise ValueError("invalid capacity and price")
    if len(rating_options)!=2 or any(not 1<=len(w)<=5 or len(set(w))!=len(w) or any(type(x)is not int or not 0<=x<=8 for x in w) for w in rating_options):raise ValueError("invalid direction rating menus")
    E=tuple(map(F,loss_efficiency))
    if len(E)!=2 or any(not 0<x<=1 for x in E):raise ValueError("invalid low efficiency")
    if not 1<=len(loss_sets)<=10 or any(not 1<=len(L)<=7 or len(set(L))!=len(L) or any(type(t)is not int or not 0<=t<h for t in L) for L in loss_sets):raise ValueError("invalid alternative onset lists")
    events=[(-1,0),*map(tuple,outages)]
    results=[]
    for loss in loss_sets:
        scenarios=[(a,n,k) for a,n in events for k in sorted(loss)]
        if len(scenarios)>64:raise ValueError("scenario menu too large")
        profiles=[[list(r[:4])+[int(not a<=t<a+n),int(t==k)]
                   for t,r in enumerate(rows)] for a,n,k in scenarios]
        info=[]
        for t in range(h):
            P=[tuple(map(tuple,g[:t+1])) for g in profiles]
            info.append([P.index(x) for x in P])
        for grace in sorted({tuple(z) for z in grace_options}):
            deadlines=[]
            for a,n,_ in scenarios:
                deadlines.append([tuple(f if a>=0 and a+n+g-1<=t<a+n+g-1+w else 0
                                        for f,g,w in zip(restored_floor,grace,hold_by_site)) for t in range(h)])
            options=[]
            for ((a,c),(b,d)),(pos,neg) in product(product(*storage_options),product(*rating_options)):
                ans=model([a,b],profiles,info,deadlines,(pos,neg),((F(1),F(1)),E))
                if ans is not None:options.append(dict(cost=c+d,capacity=[a,b],ratings=[pos,neg],policy=ans))
            def objective(x):return (x["cost"],*x["ratings"])
            front=[]
            for x in sorted(options,key=lambda s:(objective(s),s["capacity"])):
                q=objective(x)
                if not any(all(a<=b for a,b in zip(objective(y),q)) for y in front):front.append(x)
            overlap=max(0,min(g+w for g,w in zip(grace,hold_by_site))-max(grace))
            results.append(dict(possible_loss_slots=loss,grace_by_site=grace,overlap_slots=overlap,frontier=front))
    return dict(calendars=events,results=results)

if __name__=="__main__":
    try:
        with open(sys.argv[1],"rb") as f:d=json.loads(f.read(65000))
        if set(d)!={"rows","storage_options","outages","restored_floor","grace_options","hold_by_site","rating_options","loss_efficiency","loss_sets"}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**d),sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError) as e:raise SystemExit(str(e))
