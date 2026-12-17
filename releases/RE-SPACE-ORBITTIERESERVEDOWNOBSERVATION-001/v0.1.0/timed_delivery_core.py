"""Exact storage viability with direction-specific received energy."""
from itertools import product
import json,sys

def model(cap,profiles,partitions,reserve_deadlines,ratings,eff):
    k=len(profiles);N=len(partitions)
    if not 1<=N<=9 or not 1<=k<=64 or len(cap)!=2 or any(type(x)is not int or not 0<=x<=4 for x in cap):raise ValueError("invalid dimensions")
    if any(len(p)!=N or any(len(r)!=6 or any(type(x)is not int or not 0<=x<=8 for x in r) or r[4] not in (0,1) or not 0<=r[5]<len(eff) for r in p) for p in profiles):raise ValueError("invalid profile")
    if any(len(p)!=k or any(type(x)is not int or not 0<=x<k for x in p) for p in partitions):raise ValueError("invalid labels")
    for t,labels in enumerate(partitions):
        for i,j in product(range(k),repeat=2):
            if labels[i]==labels[j] and ((profiles[i][t][:5]!=profiles[j][t][:5] or (profiles[i][t][4] and profiles[i][t][5]!=profiles[j][t][5])) or (t and partitions[t-1][i]!=partitions[t-1][j])):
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
                    da,ga,db,gb,on,e=profiles[inds[0]][t];pos,neg=(x*on for x in ratings);rule={}; current=eff[e]
                    floors=[reserve_deadlines[i][t] for i in inds if reserve_deadlines[i][t] is not None]
                    yes={q for q in yes if all(all(a>=b for a,b in zip(q,floor)) for floor in floors)}
                    for a,b in S:
                        for u,v in sorted(yes):
                            for q in sorted(range(-neg,pos+1),key=lambda z:(abs(z),z)):
                                if q>=0:x,y=-q,(current[0]*q).__floor__()
                                else:x,y=(current[1]*(-q)).__floor__(),q
                                if 0<=u-a+da-x<=ga and 0<=v-b+db-y<=gb:
                                    rule[a,b]=((u,v),q)
                                    break
                            if (a,b) in rule:break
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
