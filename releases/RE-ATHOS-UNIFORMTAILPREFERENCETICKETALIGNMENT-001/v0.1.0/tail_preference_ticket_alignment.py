from fractions import Fraction as F
from math import gcd
def earliest(k, lower, stride, target):
    if any(type(x)!=int or x<1 for x in (k,lower,stride)):
        raise ValueError("positive integers required")
    g=F(target)
    if not 0<g<=1:
        raise ValueError("positive confidence at most one required")
    slack=1-k*g
    if slack<0:return None
    if slack==0:
        return ((lower+k-1)//k)*k if stride%k==0 else None
    period=k//gcd(k,stride)
    result=[]
    for start in range(lower,lower+k):
        bound=F(start)
        for j in range(period):
            v=start+j*stride
            bound=max(bound,F(v%k,1)/slack-j*stride)
        t=max(0,-((start-bound)//k))
        result.append(start+k*t)
    return min(result)
