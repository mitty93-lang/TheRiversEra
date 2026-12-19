from fractions import Fraction as F
from price_breaks import support,value
def least_regret(u,v,a,b,e,low,high):
    low,high=F(low),F(high)
    if not 0<low<=high:raise ValueError("positive ordered price interval required")
    s=support(u,v,a,b,e)
    if not s:return None
    A,B=value(s,low),value(s,high)
    k=a+b;n=k+e+1;T=2*k+e+1
    candidates=set(s)
    lo=max(k+1,T-v);hi=min(n-1,u)
    if lo<=hi and low<high:
        cross=(B-A)/(high-low)
        q=cross.numerator//cross.denominator
        for x in (q,q+1):
            i=min(hi,max(lo,x))
            candidates.add((i,T-i))
    return min((max(low*i+j-A,high*i+j-B),i+j,i,j) for i,j in candidates)
