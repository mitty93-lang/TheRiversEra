from fractions import Fraction as F
from heapq import heappush,heappop

def first_increments(k,strides):
    if type(k)!=int or k<1 or not strides or any(type(x)!=int or x<1 for x in strides):
        raise ValueError("positive integer cover size and nonempty positive strides required")
    dist={0:0}; queue=[(0,0)]
    while queue:
        d,r=heappop(queue)
        if dist[r]!=d:continue
        for s in strides:
            n=d+s;j=n%k
            if j not in dist or n<dist[j]:
                dist[j]=n;heappush(queue,(n,j))
    return tuple(sorted(dist.values()))

def earliest_variable_steps(k,lower,strides,target):
    strides=tuple(strides)
    first=first_increments(k,strides)
    g=F(target)
    if type(lower)!=int or lower<1 or not 0<g<=1:raise ValueError("invalid lower or confidence")
    slack=1-k*g
    if slack<0:return None
    if slack==0:return ((lower+k-1)//k)*k if first==(0,) else None
    values=[]
    for b in range(lower,lower+k):
        deficit=max(F((b+d)%k)/slack-b-d for d in first)
        values.append(b+k*max(0,-((-deficit)//k)))
    return min(values)
