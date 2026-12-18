from fractions import Fraction as F
from heapq import heappush,heappop
def earliest_increments(k,regular,exception,rests):
    regular=tuple(regular);rests=tuple(rests);cap=len(rests)
    if type(k)!=int or k<1 or any(type(v)!=int or v<0 for v in rests) or not regular or any(type(v)!=int or v<1 for v in (*regular,exception)):
        raise ValueError("invalid cover, stride or quota")
    best={(0,0,0):0}; queue=[(0,0,0,0)]
    while queue:
        d,r,c,t=heappop(queue)
        if best[r,c,t]!=d:continue
        edges=[(s,c,max(0,t-s)) for s in regular]
        if c<cap and t==0:edges.append((exception,c+1,rests[c]))
        for s,u,v in edges:
            n=d+s; key=(n%k,u,v)
            if key not in best or n<best[key]:
                best[key]=n;heappush(queue,(n,key[0],u,v))
    mins={}
    for (r,c,t),d in best.items():mins[r]=min(d,mins.get(r,d))
    return tuple(sorted(mins.values()))
def earliest_with_placement(k,lower,regular,exception,rests,target):
    offsets=earliest_increments(k,regular,exception,rests);g=F(target)
    if type(lower)!=int or lower<1 or not 0<g<=1:raise ValueError("invalid budget or confidence")
    slack=1-k*g
    if slack<0:return None
    if slack==0:return ((lower+k-1)//k)*k if offsets==(0,) else None
    return min(b+k*max(0,-((-max(F((b+d)%k)/slack-b-d for d in offsets))//k))
               for b in range(lower,lower+k))
