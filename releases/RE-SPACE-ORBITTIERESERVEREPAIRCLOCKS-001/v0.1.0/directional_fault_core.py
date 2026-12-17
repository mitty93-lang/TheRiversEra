"""Exact viability with separate directional ratings for two-site cyclic storage."""
from itertools import product
import json,sys

def model(cap,profiles,partitions,reserve_deadlines,ratings):
    k=len(profiles);N=len(partitions)
    if not 1<=N<=9 or not 1<=k<=64 or len(cap)!=2 or any(type(x)is not int or not 0<=x<=4 for x in cap):raise ValueError("invalid dimensions")
    if any(len(p)!=N or any(len(r)!=6 or any(type(x)is not int or not 0<=x<=8 for x in r) or any(x not in (0,1) for x in r[-2:]) for r in p) for p in profiles):raise ValueError("invalid profile")
    if any(len(p)!=k or any(type(x)is not int or not 0<=x<k for x in p) for p in partitions):raise ValueError("invalid labels")
    for t,labels in enumerate(partitions):
        for i,j in product(range(k),repeat=2):
            if labels[i]==labels[j] and (profiles[i][t]!=profiles[j][t] or (t and partitions[t-1][i]!=partitions[t-1][j])):
                raise ValueError("partitions must refine and reveal current loads and availability")
    S=list(product(*(range(x+1) for x in cap)))
    def find(part):
        for start in S:
            future={i:{start:None} for i in set(part[-1])}; policies=[]
            for t in range(N-1,-1,-1):
                present={}
                for label in sorted(set(part[t])):
                    inds=[i for i in range(k) if part[t][i]==label]
                    yes=set.intersection(*(set(future[c]) for c in (set(part[t+1][i] for i in inds) if t+1<N else {label})))
                    da,ga,db,gb,onp,onn=profiles[inds[0]][t];pos,neg=(ratings[0]*onp,ratings[1]*onn);rule={}
                    floor=reserve_deadlines[inds[0]][t]
                    if floor is not None:yes={q for q in yes if all(a>=b for a,b in zip(q,floor))}
                    for a,b in S:
                        for u,v in sorted(yes):
                            l=max(a-da-u,v-b+db-gb,-neg);h=min(a+ga-da-u,v-b+db,pos)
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
                return dict(ratings=ratings,initial=start,paths=paths)
    return find(partitions)
