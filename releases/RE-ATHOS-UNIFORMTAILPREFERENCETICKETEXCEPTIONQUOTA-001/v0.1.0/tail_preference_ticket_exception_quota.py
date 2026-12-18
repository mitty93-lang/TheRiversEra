from fractions import Fraction as F
from heapq import heappush,heappop
def earliest_increments(k,regular,exception,cap):
    regular=tuple(regular)
    if type(k)!=int or k<1 or type(cap)!=int or cap<0 or not regular or any(type(v)!=int or v<1 for v in (*regular,exception)):
        raise ValueError("invalid cover, stride or quota")
    best={(0,0):0}; queue=[(0,0,0)]
    while queue:
        d,r,c=heappop(queue)
        if best[r,c]!=d:continue
        edges=[(s,c) for s in regular]
        if c<cap:edges.append((exception,c+1))
        for s,u in edges:
            n=d+s; key=(n%k,u)
            if key not in best or n<best[key]:
                best[key]=n;heappush(queue,(n,key[0],u))
    mins={}
    for (r,c),d in best.items():mins[r]=min(d,mins.get(r,d))
    return tuple(sorted(mins.values()))
def earliest_with_quota(k,lower,regular,exception,cap,target):
    offsets=earliest_increments(k,regular,exception,cap);g=F(target)
    if type(lower)!=int or lower<1 or not 0<g<=1:raise ValueError("invalid budget or confidence")
    slack=1-k*g
    if slack<0:return None
    if slack==0:return ((lower+k-1)//k)*k if offsets==(0,) else None
    return min(b+k*max(0,-((-max(F((b+d)%k)/slack-b-d for d in offsets))//k))
               for b in range(lower,lower+k))
