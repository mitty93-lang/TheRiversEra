"""Finite cyclic two-store minimum transfer with a fixed common pre-reveal policy."""
from itertools import product
import json,sys

def solve(cap,profiles):
    if len(cap)!=2 or any(type(c)is not int or not 0<=c<=4 for c in cap) or len(profiles)!=2 or not 1<=len(profiles[0])==len(profiles[1])<=10:raise ValueError("invalid dimensions")
    if any(len(r)!=5 or any(type(x)is not int or not 0<=x<=8 for x in r) or r[-1] not in (0,1) for p in profiles for r in p):raise ValueError("invalid phase")
    S=list(product(*(range(x+1) for x in cap)))
    a,b=profiles;j=next((i for i in range(len(a)) if a[i]!=b[i]),len(a))
    def edges(r,k,u):
        da,ga,db,gb,on=r;x,y=u;lim=k*on
        for t,v in S:
            l=max(x-da-t,v-y+db-gb,-lim);h=min(x+ga-da-t,v-y+db,lim)
            if l<=h:yield (t,v),max(l,min(h,0))
    def walks(rows,k,start):
        d={start:()}
        for r in rows:
            e={}
            for u,trace in d.items():
                for v,q in edges(r,k,u):e.setdefault(v,trace+((u,v,q),))
            d=e
        return d
    def feasibility(k,late):
        for s in S:
            if not late:
                witnesses=[walks(p,k,s).get(s) for p in profiles]
                if None not in witnesses:return s,witnesses
            else:
                same=walks(a[:j],k,s)
                for v,pre in same.items():
                    branches=[walks(p[j:],k,v).get(s) for p in profiles]
                    if None not in branches:return s,[pre+r for r in branches]
    peak_bound=max(sum(cap)+max(r[1],r[3]) for p in profiles for r in p)
    def best(late):
        if feasibility(peak_bound,late) is None:return None
        x,y=0,peak_bound
        while x<y:
            m=(x+y)//2
            if feasibility(m,late) is None:x=m+1
            else:y=m
        i,o=feasibility(x,late);return dict(peak=x,initial=i,paths=o)
    return dict(identical_prefix_slots=j,disclosed=best(False),delayed=best(True))
if __name__=="__main__":
    try:
        with open(sys.argv[1],encoding="utf-8") as f:d=json.loads(f.read(32769))
        if set(d)!={"cap","profiles"}:raise ValueError("invalid keys")
        print(json.dumps(solve(**d),sort_keys=True))
    except (ValueError,TypeError,KeyError,IndexError,OSError) as e:raise SystemExit(str(e))
