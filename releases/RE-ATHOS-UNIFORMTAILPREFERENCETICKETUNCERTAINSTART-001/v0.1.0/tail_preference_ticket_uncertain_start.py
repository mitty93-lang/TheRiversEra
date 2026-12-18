from fractions import Fraction as F
from math import gcd
def earliest_uncertain(k, lower, stride, width, target):
    if any(type(x)!=int or x<1 for x in (k,lower,stride)) or type(width)!=int or width<0:
        raise ValueError("invalid integer budget, cover or width")
    target=F(target)
    if not 0<target<=1:raise ValueError("confidence outside (0,1]")
    slack=1-k*target
    if slack<0:return None
    if k==1:return lower
    if slack==0:
        return ((lower+k-1)//k)*k if width==0 and stride%k==0 else None
    period=k//gcd(k,stride)
    first={}
    for offset in range(min(width+1,k)):
        for j in range(period):
            d=offset+j*stride
            r=d%k
            first[r]=min(first.get(r,d),d)
    result=[]
    for b in range(lower,lower+k):
        need=max(F((b+d)%k,1)/slack-b-d for d in first.values())
        blocks=max(0,-((-need)//k))
        result.append(b + k*blocks)
    return min(result)
