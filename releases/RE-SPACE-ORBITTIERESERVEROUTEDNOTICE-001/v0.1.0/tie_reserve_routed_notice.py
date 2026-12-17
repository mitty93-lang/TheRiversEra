"""Exact nonanticipative frontier for route-constrained reserve notices after directional restoration."""
import json,sys
from itertools import product
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from directional_fault_core import model

def solve(rows,storage_options,calendars,restored_floor,grace_by_site,hold_by_site,rating_options,lag_profiles,route_options):
    h=len(rows)
    if not 1<=h<=7 or any(len(r)!=5 or r[4]!=1 for r in rows):raise ValueError("healthy tie baseline required")
    if not 1<=len(calendars)<=12 or any(len(z)!=3 or any(type(x)is not int for x in z) or min(z)<0 or max(z[1:])<1 or z[0]+max(z[1:])>=h for z in calendars):raise ValueError("invalid onset/forward-duration/reverse-duration calendar")
    if len(grace_by_site)!=2 or any(type(t)is not int or not 1<=t<=h for t in grace_by_site):raise ValueError("invalid fixed grace")
    if len(restored_floor)!=2 or any(type(x)is not int or not 0<=x<=4 for x in restored_floor):raise ValueError("invalid reserve floor")
    if len(hold_by_site)!=2 or any(type(x)is not int or not 1<=x<=h for x in hold_by_site):raise ValueError("invalid fixed holds")
    if not 1<=len(lag_profiles)<=5 or any(len(z)!=2 or any(type(x)is not int or not 0<=x<=3 for x in z) for z in lag_profiles):raise ValueError("invalid contract lag pairs")
    if any(max(s+v+da+g0+w0-1,s+u+db+g1+w1-1)>h
           for s,u,v in calendars for da,db in lag_profiles
           for (g0,g1),(w0,w1) in [(grace_by_site,hold_by_site)]):raise ValueError("reserve checks must fit all declared lag traces")
    if len(storage_options)!=2 or any(not 1<=len(s)<=4 for s in storage_options):raise ValueError("invalid menu")
    for s in storage_options:
        if len({a for a,c in s})!=len(s) or any(type(a)is not int or not 0<=a<=4 or type(c)is not int or not 0<=c<=999 for a,c in s):raise ValueError("invalid capacity and price")
    if len(rating_options)!=2 or any(not 1<=len(w)<=5 or len(set(w))!=len(w) or any(type(x)is not int or not 0<=x<=8 for x in w) for w in rating_options):raise ValueError("invalid direction rating menus")
    if not 1<=len(route_options)<=12 or any(len(R)!=2 or any(len(a)!=2 or type(a[0]) is not int or a[0] not in (-1,0,1,2) or type(a[1]) is not int or not 0<=a[1]<=h for a in R) for R in route_options):raise ValueError("invalid route plan")
    events=[(-1,0,0)]+list(map(tuple,calendars))
    tags=sorted(set(map(tuple,lag_profiles)))
    all_events=[(z,L) for z in events for L in tags]
    if len(all_events)>64:raise ValueError("too many combined scenarios")
    profiles=[[list(r[:4])+[int(not a<=t<a+u),int(not a<=t<a+v)]
               for t,r in enumerate(rows)] for (a,u,v),_ in all_events]
    results=[]
    for route in sorted({tuple(map(tuple,R)) for R in route_options}):
        delivery=[[next((t for t in range(send,h) if ch==2 or ch>=0 and g[t][4+ch]),h) for ch,send in route] for g in profiles]
        info=[]
        for t in range(h):
            prefix=[(tuple(x if t>=due else -1 for x,due in zip(L,when)),tuple(map(tuple,g[:t+1]))) for g,(_,L),when in zip(profiles,all_events,delivery)]
            info.append([prefix.index(x) for x in prefix])
        raw=[]
        for (a,u,v),(la,lb) in all_events:
            start=(a+v+la,a+u+lb)
            raw.append([tuple(f if a>=0 and r+g-1<=t<r+g-1+w else 0
                           for f,r,g,w in zip(restored_floor,start,grace_by_site,hold_by_site)) for t in range(h)])
        # The same action must satisfy every still possible contract floor.
        ceilings=[]
        for t in range(h):
            frames=info[t]
            ceilings.append({j:tuple(max(raw[i][t][k] for i,x in enumerate(frames) if x==j) for k in range(2)) for j in set(frames)})
        deadlines=[[ceilings[t][info[t][i]] for t in range(h)] for i in range(len(all_events))]
        options=[]
        for ((a,c),(b,d)),(pos,neg) in product(product(*storage_options),product(*rating_options)):
            ans=model([a,b],profiles,info,deadlines,(pos,neg))
            if ans is not None:options.append(dict(cost=c+d,capacity=[a,b],ratings=[pos,neg],policy=ans))
        def objective(x):return (x["cost"],*x["ratings"])
        front=[]
        for x in sorted(options,key=lambda s:(objective(s),s["capacity"])):
            q=objective(x)
            if not any(all(a<=b for a,b in zip(objective(y),q)) for y in front):front.append(x)
        results.append(dict(routes=route,delivery_slots=delivery,frontier=front))
    return dict(scenario_order=all_events,results=results)

if __name__=="__main__":
    try:
        with open(sys.argv[1],"rb") as f:d=json.loads(f.read(65000))
        if set(d)!={"rows","storage_options","calendars","restored_floor","grace_by_site","hold_by_site","rating_options","lag_profiles","route_options"}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**d),sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError) as e:raise SystemExit(str(e))
