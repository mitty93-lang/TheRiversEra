"""Exact nonanticipative frontier for direction-specific repair clocks and fixed-duration reserve promises."""
import json,sys
from itertools import product
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from directional_fault_core import model

def solve(rows,storage_options,calendars,restored_floor,grace_by_site,hold_by_site,rating_options,clock_options):
    h=len(rows)
    if not 1<=h<=7 or any(len(r)!=5 or r[4]!=1 for r in rows):raise ValueError("healthy tie baseline required")
    if not 1<=len(calendars)<=12 or any(len(z)!=3 or any(type(x)is not int for x in z) or min(z)<0 or max(z[1:])<1 or z[0]+max(z[1:])>=h for z in calendars):raise ValueError("invalid onset/forward-duration/reverse-duration calendar")
    if len(grace_by_site)!=2 or any(type(t)is not int or not 1<=t<=h for t in grace_by_site):raise ValueError("invalid fixed grace")
    if len(restored_floor)!=2 or any(type(x)is not int or not 0<=x<=4 for x in restored_floor):raise ValueError("invalid reserve floor")
    if len(hold_by_site)!=2 or any(type(x)is not int or not 1<=x<=h for x in hold_by_site):raise ValueError("invalid fixed holds")
    if any(s+max(u,v)+max(g+x-1 for g,x in zip(grace_by_site,hold_by_site))>h for s,u,v in calendars):raise ValueError("sustained windows must fit every clock and calendar")
    if not 1<=len(clock_options)<=2 or len(set(clock_options))!=len(clock_options) or any(x not in ["common","incoming"] for x in clock_options):raise ValueError("invalid clock rule menu")
    if len(storage_options)!=2 or any(not 1<=len(s)<=4 for s in storage_options):raise ValueError("invalid menu")
    for s in storage_options:
        if len({a for a,c in s})!=len(s) or any(type(a)is not int or not 0<=a<=4 or type(c)is not int or not 0<=c<=999 for a,c in s):raise ValueError("invalid capacity and price")
    if len(rating_options)!=2 or any(not 1<=len(w)<=5 or len(set(w))!=len(w) or any(type(x)is not int or not 0<=x<=8 for x in w) for w in rating_options):raise ValueError("invalid direction rating menus")
    events=[(-1,0,0)]+list(map(tuple,calendars))
    profiles=[[list(r[:4])+[int(not a<=t<a+u),int(not a<=t<a+v)]
               for t,r in enumerate(rows)] for a,u,v in events]
    info=[]
    for t in range(h):
        prefixes=[tuple(map(tuple,g[:t+1])) for g in profiles]
        info.append([prefixes.index(x) for x in prefixes])
    results=[]
    for clock in clock_options:
        deadlines=[]
        for a,u,v in events:
            stop=(a+max(u,v),)*2 if clock=="common" else (a+v,a+u)
            deadlines.append([tuple(f if a>=0 and r+g-1<=t<r+g-1+w else 0
                                    for f,r,g,w in zip(restored_floor,stop,grace_by_site,hold_by_site)) for t in range(h)])
        options=[]
        for ((a,c),(b,d)),(pos,neg) in product(product(*storage_options),product(*rating_options)):
            ans=model([a,b],profiles,info,deadlines,(pos,neg))
            if ans is not None:options.append(dict(cost=c+d,capacity=[a,b],ratings=[pos,neg],policy=ans))
        def objective(x):return (x["cost"],*x["ratings"])
        front=[]
        for x in sorted(options,key=lambda s:(objective(s),s["capacity"])):
            q=objective(x)
            if not any(all(a<=b for a,b in zip(objective(y),q)) for y in front):front.append(x)
        results.append(dict(clock=clock,frontier=front))
    return dict(calendars=events,grace_by_site=grace_by_site,results=results)

if __name__=="__main__":
    try:
        with open(sys.argv[1],"rb") as f:d=json.loads(f.read(65000))
        if set(d)!={"rows","storage_options","calendars","restored_floor","grace_by_site","hold_by_site","rating_options","clock_options"}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**d),sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError) as e:raise SystemExit(str(e))
