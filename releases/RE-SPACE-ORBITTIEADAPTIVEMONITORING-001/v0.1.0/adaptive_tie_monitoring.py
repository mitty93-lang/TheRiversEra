"""Adaptive and fixed minimum worst-case monitoring at decision checkpoints."""
from collections import defaultdict
from functools import lru_cache
from itertools import product
import json
import sys


def solve(horizon, scenarios, checkpoints, costs):
    if type(horizon) is not int or not 1<=horizon<=12:raise ValueError("horizon must be 1 to 12")
    if not isinstance(checkpoints,(list,tuple)) or not checkpoints or any(type(t) is not int or not 0<=t<horizon for t in checkpoints):
        raise ValueError("valid checkpoints required")
    if not isinstance(costs,(list,tuple)) or len(costs)!=horizon or any(type(c) is not int or not 0<=c<=1000000 for c in costs):
        raise ValueError("one nonnegative integer cost per slot")
    if not isinstance(scenarios,(list,tuple)) or not 1<=len(scenarios)<=128:
        raise ValueError("1 to 128 scenario rows")
    X=set()
    for row in scenarios:
        if not isinstance(row,(list,tuple)) or len(row)!=3 or any(type(t) is not int for t in row):
            raise ValueError("calendar is [outage_start, outage_length, loss_slot]")
        a,n,k=row
        if not 0<=a<horizon or not 1<=n<=horizon-a or not 0<=k<horizon:raise ValueError("calendar outside horizon")
        X.add(tuple(row))
    cp=set(checkpoints); stop=max(cp)+1
    rows=[(-1,0,-1),*sorted(X)]
    status=[tuple((a<=t<a+n,t==k) for t in range(stop)) for a,n,k in rows]
    U=tuple(range(len(rows)))
    def blocks(ids,key):
        groups=defaultdict(list)
        for i in ids:groups[key(i)].append(i)
        return {k:tuple(v) for k,v in groups.items()}
    def coherent(t,g):
        return t not in cp or len({status[i][:t+1] for i in g})==1

    @lru_cache(None)
    def work(t,cluster):
        if t==stop:return 0,()
        free=blocks(cluster,lambda i:(True,None) if status[i][t][0] else (False,status[i][t][1]))
        decisions=[];worst=0
        for key,g in sorted(free.items(),key=lambda q:str(q[0])):
            alternatives=[]
            for buys in range(2 if key[0] else 1):
                finer=blocks(g,lambda i:status[i][t][1]) if buys else {None:g}
                cells=[]
                for val,G in finer.items():
                    if not coherent(t,G):break
                    ans=work(t+1,G)
                    if ans is None:break
                    cells.append((val,G,*ans))
                else:
                    worst_branch=max(z[2] for z in cells)+costs[t]*buys
                    alternatives.append((worst_branch,buys,cells))
            if not alternatives:return None
            price,buys,cells=min(alternatives,key=lambda z:z[:2])
            worst=max(worst,price)
            decisions.append({"down":key[0],"ordinary_marker":key[1],"calendar_ids":list(g),"monitor":bool(buys),
                              "branches":[{"paid_marker":v,"calendar_ids":list(G),"next":ls} for v,G,w,ls in cells]})
        return worst,tuple(decisions)
    score,policy=work(0,U)
    out=[]
    for bits in product((False,True),repeat=stop):
        seen=[tuple((down,marker if not down or bits[t] else None) for t,(down,marker) in enumerate(st)) for st in status]
        if any(not all(coherent(t,G) for G in blocks(U,lambda i:seen[i][:t+1]).values()) for t in cp):continue
        v=max(sum(costs[t] for t,(down,marker) in enumerate(st) if down and bits[t]) for st in status)
        slots=tuple(i for i,b in enumerate(bits) if b)
        out.append((v,len(slots),slots))
    fixed=min(out)
    return {"calendars":[list(r) for r in rows],"checkpoints":sorted(cp),"adaptive_worst_cost":score,
            "fixed_worst_cost":fixed[0],"fixed_slots":list(fixed[2]),"policy_by_free_observation":policy}


def main():
    if len(sys.argv)!=2:raise SystemExit("usage: python adaptive_tie_monitoring.py EXAMPLE.json")
    try:
        with open(sys.argv[1],"rb") as f:body=f.read(65537)
        if len(body)>65536:raise ValueError("input too large")
        d=json.loads(body)
        if not isinstance(d,dict) or set(d)!={"profiles"} or not isinstance(d["profiles"],list) or not 1<=len(d["profiles"])<=10:
            raise ValueError("expected named profiles")
        out={}
        for x in d["profiles"]:
            if not isinstance(x,dict) or set(x)!={"name","horizon","scenarios","checkpoints","costs"} or type(x["name"]) is not str or x["name"] in out:
                raise ValueError("invalid or duplicate profile")
            out[x["name"]]=solve(**{k:v for k,v in x.items() if k!='name'})
        print(json.dumps(out,sort_keys=True))
    except (ValueError,TypeError,OSError) as e:raise SystemExit(str(e))

if __name__=="__main__":main()
