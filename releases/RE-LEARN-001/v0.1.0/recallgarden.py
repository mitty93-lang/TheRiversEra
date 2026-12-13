"""Plan fixed-length review sessions against a local calendar."""
import argparse,heapq,json,re,sys
from dataclasses import dataclass
from datetime import date,timedelta
from pathlib import Path

MAX_BYTES=524288
def keys(x,names):
    expected=set(names.split())
    if not isinstance(x,dict) or set(x)!=expected:
        raise ValueError("expected fields: "+", ".join(sorted(expected)))
def number(x,key,lo,hi):
    if type(x) is not int or not lo<=x<=hi:raise ValueError(f"{key}: expected integer from {lo} to {hi}")
    return x
def day(x):
    if not isinstance(x,str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",x):raise ValueError("dates require YYYY-MM-DD")
    return date.fromisoformat(x)

@dataclass
class Edge:
    v:int
    reverse:int
    cap:int
    cost:int

def edge(graph,a,b,cap,cost):
    forward=Edge(b,len(graph[b]),cap,cost)
    graph[b].append(Edge(a,len(graph[a]),0,-cost))
    graph[a].append(forward)
    return forward

def minimum_matching(options,capacities):
    """Maximize scheduled reviews, then minimize the sum of absolute day shifts."""
    n=len(options);end=1+n+len(capacities)
    g=[[] for _ in range(end+1)]
    keep=[]
    for i,opts in enumerate(options,1):
        edge(g,0,i,1,0)
        keep.append({j:edge(g,i,n+1+j,1,cost) for j,cost in opts})
    for j,c in enumerate(capacities,n+1):edge(g,j,end,c,0)
    potential=[0]*len(g)
    while True:
        dist=[None]*len(g);prev=[None]*len(g)
        dist[0]=0;queue=[(0,0)]
        while queue:
            current,u=heapq.heappop(queue)
            if dist[u]!=current:continue
            for j,e in enumerate(g[u]):
                if not e.cap:continue
                d=current+e.cost+potential[u]-potential[e.v]
                if dist[e.v] is None or d<dist[e.v]:
                    dist[e.v]=d;prev[e.v]=(u,j)
                    heapq.heappush(queue,(d,e.v))
        if dist[end] is None:break
        for i,d in enumerate(dist):
            if d is not None:potential[i]+=d
        v=end
        while v:
            u,j=prev[v];e=g[u][j]
            e.cap-=1;g[v][e.reverse].cap+=1;v=u
    return [next((j for j,e in opts.items() if e.cap==0),None) for opts in keep]

def validate(x):
    keys(x,"as_of minutes_per_review available topics")
    now=day(x["as_of"]);size=number(x["minutes_per_review"],"review length",5,180)
    slots=x["available"]
    if not isinstance(slots,list) or not 1<=len(slots)<=366:raise ValueError("list 1–366 available dates")
    capacity={}
    for a in slots:
        keys(a,"date minutes");d=day(a["date"])
        if not 0<=(d-now).days<366 or d in capacity:raise ValueError("availability dates must be unique and within the next 366 days")
        capacity[d]=number(a["minutes"],"available minutes",0,1440)
    topics=x["topics"]
    if not isinstance(topics,list) or not 1<=len(topics)<=200:raise ValueError("supply 1–200 topics")
    ids=set();requests=[]
    for t in topics:
        keys(t,"id learned_on due reviews")
        name=t["id"]
        if not isinstance(name,str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,39}",name) or name in ids:
            raise ValueError("topic ids must be unique and begin with an ASCII letter")
        ids.add(name)
        start=day(t["learned_on"]);gap=(day(t["due"])-start).days
        if not 2<=gap<=365:raise ValueError(f"{name}: due date must be 2–365 days after learning")
        review=t["reviews"]
        if not isinstance(review,list) or not 1<=len(review)<=10:raise ValueError(f"{name}: supply 1–10 review windows")
        prev=start
        for index,r in enumerate(review,1):
            keys(r,"after_days flex_days")
            offset=number(r["after_days"],"after_days",1,gap-1)
            flex=number(r["flex_days"],"flex_days",0,30)
            target=start+timedelta(days=offset)
            lo=start+timedelta(days=max(1,offset-flex))
            hi=start+timedelta(days=min(gap-1,offset+flex))
            if lo<=prev:raise ValueError(f"{name}: review windows must be chronological and nonoverlapping")
            requests.append((name,index,target,lo,hi));prev=hi
            if len(requests)>200:raise ValueError("maximum 200 review requests")
    return now,size,capacity,sorted(requests)

def plan(x):
    now,size,capacity,requests=validate(x)
    days=sorted(d for d,m in capacity.items() if m>=size)
    options=[[(j,abs((d-target).days)) for j,d in enumerate(days) if lo<=d<=hi]
             for _,_,target,lo,hi in requests]
    assignment=minimum_matching(options,[capacity[d]//size for d in days])
    scheduled=[];missing=[];loads=dict.fromkeys(capacity,0)
    for (name,i,target,lo,hi),selected,candidates in zip(requests,assignment,options,strict=True):
        item={"topic":name,"review":i,"target":str(target),"window":[str(lo),str(hi)]}
        if selected is None:
            reason=("window_before_plan_start" if hi<now else "capacity_conflict" if candidates else "no_full_slot_in_window")
            missing.append({**item,"reason":reason,"available_candidates":[str(days[k]) for k,_ in candidates]})
        else:
            d=days[selected];loads[d]+=size
            scheduled.append({**item,"scheduled":str(d),"shift_days":(d-target).days,"minutes":size})
    scheduled.sort(key=lambda a:(a["scheduled"],a["topic"],a["review"]))
    return {"schema":"recallgarden.plan.v1","complete":not missing,"scheduled":scheduled,"unscheduled":missing,
            "requested_reviews":len(requests),"scheduled_count":len(scheduled),
            "total_shift_days":sum(abs(a["shift_days"]) for a in scheduled),
            "daily_capacity":[{"date":str(d),"available_minutes":capacity[d],"assigned_minutes":loads[d],
                               "remaining_minutes":capacity[d]-loads[d]} for d in sorted(capacity)]}

def unique(pairs):
    obj={}
    for k,v in pairs:
        if k in obj:raise ValueError(f"duplicate JSON field: {k}")
        obj[k]=v
    return obj

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan",type=Path)
    p.add_argument("--strict",action="store_true",help="exit 1 for unscheduled reviews")
    a=p.parse_args()
    try:
        with a.plan.open("rb") as f:raw=f.read(MAX_BYTES+1)
        if len(raw)>MAX_BYTES:raise ValueError("input exceeds 512 KiB")
        result=plan(json.loads(raw.decode("utf-8-sig"),object_pairs_hook=unique))
    except (OSError,ValueError,OverflowError,RecursionError) as exc:
        p.exit(2,f"recallgarden: {exc}\n")
    print(json.dumps(result,indent=2,sort_keys=True))
    return int(a.strict and not result["complete"])

if __name__=="__main__":
    sys.exit(main())

