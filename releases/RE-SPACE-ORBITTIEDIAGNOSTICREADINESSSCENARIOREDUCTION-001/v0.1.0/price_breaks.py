from fractions import Fraction as F
from itertools import combinations
def support(u,v,a,b,e):
    if any(type(n)!=int or n<0 for n in (u,v,a,b,e)):raise ValueError("nonnegative integer inputs required")
    k=a+b; n=k+e+1; total=2*k+e+1
    plans=set()
    if u>=n:plans.add((n,0))
    if v>=n:plans.add((0,n))
    lo=max(k+1,total-v); hi=min(n-1,u)
    if lo<=hi:plans.update((i,total-i) for i in (lo,hi))
    return tuple(sorted(plans))
def value(plans,r):
    r=F(r)
    if r<=0:raise ValueError("positive price ratio required")
    return min((r*i+j for i,j in plans),default=None)
def breaks(plans):
    hits=set()
    for (i,j),(u,v) in combinations(plans,2):
        if i==u:continue
        r=F(v-j,i-u)
        if r>0 and r*i+j==value(plans,r):hits.add(r)
    return tuple(sorted(hits))
