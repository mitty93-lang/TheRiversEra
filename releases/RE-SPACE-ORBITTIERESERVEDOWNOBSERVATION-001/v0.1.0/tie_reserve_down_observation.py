"""Exact nonanticipative frontier for whether the loss marker is observed while the tie is down."""
import json,sys
from fractions import Fraction as F
from itertools import product
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from timed_delivery_core import model

def solve(rows,storage_options,restored_floor,grace_options,hold_by_site,rating_options,loss_efficiency,scenario_options,visible_while_down):
    if type(visible_while_down) is not bool:raise ValueError("boolean observation mode required")
    h=len(rows)
    if not 1<=h<=7 or any(len(r)!=5 or r[4]!=1 for r in rows):raise ValueError("healthy tie baseline required")
    if not 1<=len(grace_options)<=9 or any(len(g)!=2 or any(type(t)is not int or not 1<=t<=h for t in g) for g in grace_options):raise ValueError("invalid grace menu")
    if len(restored_floor)!=2 or any(type(x)is not int or not 0<=x<=4 for x in restored_floor):raise ValueError("invalid reserve floor")
    if len(hold_by_site)!=2 or any(type(x)is not int or not 1<=x<=h for x in hold_by_site):raise ValueError("invalid fixed holds")
    if len(storage_options)!=2 or any(not 1<=len(s)<=4 for s in storage_options):raise ValueError("invalid menu")
    for s in storage_options:
        if len({a for a,c in s})!=len(s) or any(type(a)is not int or not 0<=a<=4 or type(c)is not int or not 0<=c<=999 for a,c in s):raise ValueError("invalid capacity and price")
    if len(rating_options)!=2 or any(not 1<=len(w)<=5 or len(set(w))!=len(w) or any(type(x)is not int or not 0<=x<=8 for x in w) for w in rating_options):raise ValueError("invalid direction rating menus")
    E=tuple(map(F,loss_efficiency))
    if len(E)!=2 or any(not 0<x<=1 for x in E):raise ValueError("invalid low efficiency")
    if not 1<=len(scenario_options)<=12:raise ValueError("invalid scenario menu")
    for V in scenario_options:
        if not 1<=len(V)<=12:raise ValueError("invalid scenario set size")
        for a,n,k in V:
            if any(type(x) is not int for x in (a,n,k)) or not 0<=a<h or not 1<=n<=h or not 0<=k<h or a+n+max(g+w-1 for D in grace_options for g,w in zip(D,hold_by_site))>h:
                raise ValueError("invalid coupled calendar")
    results=[]
    for V in scenario_options:
        scenarios=[(-1,0,-1),*sorted(set(map(tuple,V)))]
        profiles=[[list(r[:4])+[int(not a<=t<a+n),int(t==k)]
                   for t,r in enumerate(rows)] for a,n,k in scenarios]
        info=[]
        for t in range(h):
            P=[tuple(tuple(r[:5])+((r[5] if r[4] or visible_while_down else -1),) for r in g[:t+1]) for g in profiles]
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
            results.append(dict(scenarios=scenarios,grace_by_site=grace,overlap_slots=overlap,frontier=front))
    return dict(results=results)

if __name__=="__main__":
    try:
        with open(sys.argv[1],"rb") as f:d=json.loads(f.read(65000))
        if set(d)!={"rows","storage_options","restored_floor","grace_options","hold_by_site","rating_options","loss_efficiency","scenario_options","visible_while_down"}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**d),sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError) as e:raise SystemExit(str(e))
