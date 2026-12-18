"""Exact ordered shortlist tags under a maximum individual tag price."""
from fractions import Fraction
from functools import cache

def solve(weights, prices, cap, ceiling):
    w, p = tuple(weights), tuple(prices)
    if not w or any(type(x) is not int or x <= 0 for x in w) or len(p) != 2 or any(type(x) is not int or x <= 0 for x in p):
        raise ValueError("positive integer weights and two positive symbol prices required")
    if type(cap) is not int or cap < 1 or type(ceiling) is not int or ceiling < 0:
        raise ValueError("positive shortlist cap and nonnegative ceiling required")
    sums=[0]
    for x in w: sums.append(sums[-1]+x)
    @cache
    def best(a,b,left):
        if left<0: return None
        options=[]
        if b-a<=cap: options.append((0,("",)))
        for k in range(a+1,b):
            L=best(a,k,left-p[0]); R=best(k,b,left-p[1])
            if L is not None and R is not None:
                cost=L[0]+R[0]+p[0]*(sums[k]-sums[a])+p[1]*(sums[b]-sums[k])
                options.append((cost,tuple("0"+t for t in L[1])+tuple("1"+t for t in R[1])))
        return min(options,default=None)
    ans=best(0,len(w),ceiling)
    return None if ans is None else (Fraction(ans[0],sum(w)),ans[1])

def frontier(weights,prices,cap):
    weights,prices=tuple(weights),tuple(prices)
    if not weights or len(prices)!=2: return solve(weights,prices,cap,0)
    last=None
    out=[]
    # A full binary tree on at most n nonempty leaves has depth at most n-1.
    for maximum in range((len(weights)-1)*max(prices)+1):
        ans=solve(weights,prices,cap,maximum)
        if ans is not None and (last is None or ans[0]<last):
            last=ans[0]
            out.append((maximum,*ans))
    return tuple(out)
