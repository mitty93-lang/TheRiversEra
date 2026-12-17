"""Exact finite information partitions for two-site periodic storage."""
from itertools import product
import json,sys

def model(cap,profiles,partitions):
    k=len(profiles);N=len(partitions)
    if not 1<=N<=9 or not 2<=k<=25 or len(cap)!=2 or any(type(x)is not int or not 0<=x<=4 for x in cap):raise ValueError("invalid dimensions")
    if any(len(p)!=N or any(len(r)!=5 or any(type(x)is not int or not 0<=x<=8 for x in r) or r[-1] not in (0,1) for r in p) for p in profiles):raise ValueError("invalid profile")
    if any(len(p)!=k or any(type(x)is not int or not 0<=x<k for x in p) for p in partitions):raise ValueError("invalid labels")
    for t,labels in enumerate(partitions):
        for i,j in product(range(k),repeat=2):
            if labels[i]==labels[j] and (profiles[i][t]!=profiles[j][t] or (t and partitions[t-1][i]!=partitions[t-1][j])):
                raise ValueError("partitions must refine and reveal current loads and availability")
    S=list(product(*(range(x+1) for x in cap)))
    upper=sum(cap)+max(max(r[1],r[3]) for p in profiles for r in p)
    def find(K,part):
        for start in S:
            future={i:{start:None} for i in set(part[-1])}; policies=[]
            for t in range(N-1,-1,-1):
                present={}
                for label in sorted(set(part[t])):
                    inds=[i for i in range(k) if part[t][i]==label]
                    yes=set.intersection(*(set(future[c]) for c in (set(part[t+1][i] for i in inds) if t+1<N else {label})))
                    da,ga,db,gb,on=profiles[inds[0]][t];lim=K*on;rule={}
                    for a,b in S:
                        for u,v in sorted(yes):
                            l=max(a-da-u,v-b+db-gb,-lim);h=min(a+ga-da-u,v-b+db,lim)
                            if l<=h:rule[a,b]=((u,v),max(l,min(h,0)));break
                    present[label]=rule
                policies.append(present);future=present
            if all(start in a for a in future.values()):
                paths=[]
                for i in range(k):
                    s=start;path=[]
                    for t in range(N):
                        v,q=policies[N-1-t][part[t][i]][s];path.append((s,v,q));s=v
                    paths.append(path)
                return dict(peak=K,initial=start,paths=paths)
    def first(part):
        if find(upper,part) is None:return None
        a,b=0,upper
        while a<b:
            m=(a+b)//2
            if find(m,part) is None:a=m+1
            else:b=m
        return find(a,part)
    return dict(staged=first(partitions),full=first([list(range(k)) for t in range(N)]))
if __name__=="__main__":
    try:
        with open(sys.argv[1],"rb") as f:d=json.loads(f.read(65000))
        if set(d)!={"cap","profiles","partitions"}:raise ValueError("unexpected fields")
        print(json.dumps(model(**d),sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError) as e:raise SystemExit(str(e))
