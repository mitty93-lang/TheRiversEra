from fractions import Fraction as F
from itertools import combinations
from price_breaks import support,value
def choose(u,v,a,b,e,low,high):
    low,high=F(low),F(high)
    if not 0<low<=high:raise ValueError("positive ordered interval required")
    s=support(u,v,a,b,e)
    if not s:return None
    A,B=value(s,low),value(s,high)
    def point(q):
        i,j=q
        return (low*i+j-A,high*i+j-B)
    candidates=[(max(point(q)),q,q,F(1)) for q in s]
    for p,q in combinations(s,2):
        l,h=point(p);L,H=point(q)
        delta=(l-h)-(L-H)
        if not delta:continue
        w=(H-L)/delta
        if 0<w<1:candidates.append((w*l+(1-w)*L,p,q,w))
    return min(candidates)
