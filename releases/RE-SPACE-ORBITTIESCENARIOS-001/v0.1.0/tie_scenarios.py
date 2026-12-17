"""Exact two-store cyclic transfer with one initial split across declared scenarios."""
from itertools import product
import json,sys
def model(cap,scenarios):
    if len(cap)!=2 or any(type(c)is not int or not 0<=c<=5 for c in cap) or not 1<=len(scenarios)<=4:raise ValueError("bad dimensions")
    states=list(product(*(range(c+1) for c in cap)));tables=[]
    for rows in scenarios:
        if not 1<=len(rows)<=12 or any(len(r)!=5 or any(type(x)is not int or not 0<=x<=12 for x in r) or r[4] not in (0,1) for r in rows):raise ValueError("bad profile")
        graph=[]
        for da,ga,db,gb,up in rows:
            d={}
            for a,b in states:
                edges=[]
                for s,t in states:
                    l=max(a-da-s,t-b+db-gb);h=min(a+ga-da-s,t-b+db)
                    if not up:l=max(l,0);h=min(h,0)
                    if l<=h:edges.append(((s,t),max(l,min(h,0))))
                d[a,b]=edges
            graph.append(d)
        roots={}
        for i in states:
            dp={i:(0,())}
            for d in graph:
                nxt={}
                for u,(cost,path) in dp.items():
                    for v,q in d[u]:
                        z=(max(cost,abs(q)),path+((u,v,q),))
                        if v not in nxt or z<nxt[v]:nxt[v]=z
                dp=nxt
            if i in dp:roots[i]=dp[i]
        tables.append(roots)
    independent=[min((v[0] for v in t.values()),default=None) for t in tables]
    shared=set.intersection(*(set(d) for d in tables))
    if not shared:return dict(per_scenario_peak=independent,common_peak=None,initial=None)
    k=min(shared,key=lambda i:(max(d[i][0] for d in tables),i))
    return dict(per_scenario_peak=independent,common_peak=max(d[k][0] for d in tables),
                initial=k,scenario_witnesses=[d[k][1] for d in tables])
if __name__=="__main__":
    try:
        with open(sys.argv[1],encoding="utf-8") as f:d=json.loads(f.read(65537))
        if set(d)!={"cap","scenarios"}:raise ValueError("unexpected fields")
        print(json.dumps(model(**d),sort_keys=True))
    except (ValueError,TypeError,KeyError,IndexError,OSError) as e:raise SystemExit(str(e))
