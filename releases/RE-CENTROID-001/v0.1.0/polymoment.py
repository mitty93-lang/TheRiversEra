"""Exact classroom polygon geometry. Adam Joseph Rivers, Synthicsoft Labs LLC."""
from fractions import Fraction as F
from itertools import combinations
import argparse
import csv
import json
import re

def cross(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])

def overlaps(a,b,c,d):
    u,v=cross(a,b,c),cross(a,b,d)
    w,z=cross(c,d,a),cross(c,d,b)
    return u*v<=0 and w*z<=0 and all(max(min(a[i],b[i]),min(c[i],d[i]))<=min(max(a[i],b[i]),max(c[i],d[i])) for i in (0,1))

def measure(points):
    p=list(points)
    if p and p[0]==p[-1]: p.pop()
    n=len(p)
    if not 3<=n<=512 or len(set(p))!=n: raise ValueError("need 3–512 distinct vertices")
    edges=list(zip(p,p[1:]+p[:1]))
    for i in range(n):
        a,b,c=p[i-1],p[i],p[(i+1)%n]
        if cross(a,b,c)==0 and sum((a[k]-b[k])*(c[k]-b[k]) for k in (0,1))>0:
            raise ValueError("adjacent edges fold back")
    for (i,(a,b)),(j,(c,d)) in combinations(enumerate(edges),2):
        if j-i not in (1,n-1) and overlaps(a,b,c,d): raise ValueError("boundary crosses or touches itself")
    area=mx=my=F(0)
    for (x,y),(u,v) in edges:
        det=x*v-u*y
        area+=det; mx+=(x+u)*det; my+=(y+v)*det
    if not area: raise ValueError("zero area")
    return {"area_exact":str(abs(area)/2),"centroid_exact":[str(mx/(3*area)),str(my/(3*area))],"orientation":"counterclockwise" if area>0 else "clockwise"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("vertices")
    a=p.parse_args()
    try:
        points=[]
        with open(a.vertices,encoding="utf-8-sig",newline="") as f:
            rows=csv.reader(f,strict=True)
            if next(rows,None)!=["x","y"]: raise ValueError("expected x,y header")
            for row in rows:
                if len(row)!=2 or len(points)>=513 or any(not re.fullmatch(r"[+-]?[0-9]{1,9}(?:[.][0-9]{1,9})?",v) for v in row): raise ValueError("invalid vertex row")
                points.append(tuple(map(F,row)))
        print(json.dumps(measure(points),indent=2))
    except (OSError,ValueError,ArithmeticError,csv.Error) as e: p.error(str(e))
if __name__=="__main__": main()
