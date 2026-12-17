"""Least-cost outage monitoring for selected decision checkpoints."""
import itertools
import json
import sys
from functools import lru_cache


def solve(horizon, scenarios, checkpoints, costs):
    if type(horizon) is not int or not 1<=horizon<=16:
        raise ValueError("horizon: integer 1 to 16")
    if not isinstance(costs,(list,tuple)) or len(costs)!=horizon or any(type(c) is not int or not 0<=c<=1000000 for c in costs):
        raise ValueError("one nonnegative integer cost per slot")
    if not isinstance(checkpoints,(list,tuple)) or not checkpoints or any(type(c) is not int or not 0<=c<horizon for c in checkpoints):
        raise ValueError("at least one checkpoint inside the horizon")
    cp=sorted(set(checkpoints))
    if not isinstance(scenarios,(list,tuple)) or not 1<=len(scenarios)<=128:
        raise ValueError("scenario menu: 1 to 128 rows")
    C=set()
    for r in scenarios:
        if not isinstance(r,(list,tuple)) or len(r)!=3 or any(type(x) is not int for x in r):
            raise ValueError("scenario: [outage_start,outage_length,loss_slot]")
        a,n,k=r
        if not 0<=a<horizon or not 1<=n<=horizon-a or not 0<=k<horizon:
            raise ValueError("scenario window outside horizon")
        C.add(tuple(r))
    rows=[(-1,0,-1),*sorted(C)]
    seen={}
    for a,b in itertools.combinations(rows,2):
        free=[];paid=[]
        for t in range(cp[-1]+1):
            da=a[0]<=t<a[0]+a[1]; db=b[0]<=t<b[0]+b[1]
            ea=t==a[2]; eb=t==b[2]
            if da!=db or not da and not db and ea!=eb:free.append(t)
            elif da and db and ea!=eb:paid.append(t)
        if not (free or paid):continue
        first=min(free+paid)
        t=next(c for c in cp if c>=first)
        if free and free[0]<=t:continue
        hit=sum(1<<p for p in paid if p<=t)
        assert hit
        seen.setdefault(hit,{"pair":[list(a),list(b)],"first_checkpoint":t})
    masks=tuple(sorted((x for x in seen if not any(y!=x and (y&x)==y for y in seen)),key=lambda x:(x.bit_count(),x)))
    def slots(x):return tuple(t for t in range(horizon) if x>>t&1)
    def score(x):
        p=slots(x);return sum(costs[i] for i in p),len(p),p
    @lru_cache(None)
    def best(chosen):
        need=next((x for x in masks if not x&chosen),0)
        if need==0:return chosen
        return min((best(chosen|(1<<j)) for j in slots(need)),key=score)
    x=best(0)
    return {"selected_slots":list(slots(x)),"cost":score(x)[0],"checkpoints":cp,"calendar_count":len(rows),
            "essential_obligations":[{"eligible_slots":list(slots(m)),**seen[m]} for m in masks]}


def main():
    if len(sys.argv)!=2:raise SystemExit("usage: python tie_checkpoint_monitoring.py EXAMPLE.json")
    try:
        with open(sys.argv[1],"rb") as f:b=f.read(65537)
        if len(b)>65536:raise ValueError("input too large")
        d=json.loads(b)
        if not isinstance(d,dict) or set(d)!={"profiles"} or not isinstance(d["profiles"],list) or not 1<=len(d["profiles"])<=20:
            raise ValueError("expected 1 to 20 named profiles")
        out={}
        for p in d["profiles"]:
            if not isinstance(p,dict) or set(p)!={"name","horizon","scenarios","checkpoints","costs"} or type(p["name"]) is not str or p["name"] in out:
                raise ValueError("invalid or duplicate profile")
            out[p["name"]]=solve(**{k:v for k,v in p.items() if k!='name'})
        print(json.dumps(out,sort_keys=True))
    except (ValueError,TypeError,OSError) as e:raise SystemExit(str(e))

if __name__=="__main__":main()
