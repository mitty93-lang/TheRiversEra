"""Minimax expected bill for a repeatable two-world circular monitoring problem."""
from itertools import combinations
from fractions import Fraction as F
def vectors(prices,cuts,cap):
    p=tuple(tuple(a) for a in prices); c=tuple(sorted(set(cuts)))
    n=len(p[0]) if len(p)==2 else 0
    if not n or any(len(a)!=n or any(type(x) is not int or x<0 for x in a) for a in p):
        raise ValueError("two equal nonempty price profiles with nonnegative integer prices required")
    if not c or any(type(i) is not int or not 0<=i<n for i in c) or type(cap) is not int or cap<1:
        raise ValueError("legal cuts and positive template cap required")
    offsets=[]
    for a in p:
        q=[0]
        for x in a+a:q.append(q[-1]+x)
        offsets.append(q)
    out={}
    for k in range(1,min(cap,len(c))+1):
        for chosen in combinations(c,k):
            ends=chosen[1:]+(chosen[0]+n,)
            bills=tuple(max(q[j]-q[i] for i,j in zip(chosen,ends)) for q in offsets)
            out.setdefault(bills,chosen)
    return out
def optimize(prices,cuts,cap):
    points=vectors(prices,cuts,cap)
    pure=min((max(v),s,v) for v,s in points.items())
    clean=[]
    for x,y in sorted(points):
        if not clean or y<clean[-1][1]:clean.append((x,y))
    hull=[]
    for v in clean:
        while len(hull)>=2:
            a,b=hull[-2:]
            if (b[0]-a[0])*(v[1]-a[1])-(b[1]-a[1])*(v[0]-a[0])>0:break
            hull.pop()
        hull.append(v)
    best=(F(pure[0]),((F(1),pure[1]),))
    for a,b in zip(hull,hull[1:]):
        da,db=a[0]-a[1],b[0]-b[1]
        if not da<0<db:continue
        w=F(db,db-da)
        value=w*a[0]+(1-w)*b[0]
        if value<best[0]:
            best=(value,((w,points[a]),(1-w,points[b])))
    return F(pure[0]),best[0],best[1]
