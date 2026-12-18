from fractions import Fraction as F
from math import gcd
def closed_offsets(k,stride,exception,rests):
    if any(type(x)!=int or x<1 for x in (k,stride,exception)):
        raise ValueError("positive integer geometry required")
    rests=tuple(rests)
    if any(type(v)!=int or v<0 for v in rests):
        raise ValueError("nonnegative integer rests required")
    period=k//gcd(k,stride)
    best={}
    threshold=0
    for used in range(len(rests)+1):
        if used>=2:
            gap=rests[used-2]
            threshold+=((gap+stride-1)//stride)*stride
        for j in range(period):
            d=threshold+used*exception+j*stride
            best[d%k]=min(d,best.get(d%k,d))
    return tuple(sorted(best.values()))
def profile(k,stride,exception,total):
    return tuple((a,total-a,closed_offsets(k,stride,exception,(a,total-a,0))) for a in range(total+1))
def survives(k,n,offsets,target):
    return all(F((n+d)//k,n+d)>=F(target) for d in offsets)
if __name__=="__main__":
    for a,b,t in profile(4,4,1,4):
        print(a,b,t,next(n for n in range(6,40) if survives(4,n,t,F(9,40))))
