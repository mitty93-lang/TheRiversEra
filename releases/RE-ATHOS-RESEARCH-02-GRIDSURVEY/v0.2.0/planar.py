"""Compute exact area and centroid of a single, simple planar polygon."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import re
import sys

def value(x):
    if not isinstance(x,str) or not re.fullmatch(r"-?[0-9]{1,9}(?:\.[0-9]{1,6})?",x):
        raise ValueError("expected bounded decimal coordinates")
    return F(x)
def unique(items):
    d={}
    for k,v in items:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def orientation(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def on(a,b,c):
    return min(a[0],b[0])<=c[0]<=max(a[0],b[0]) and min(a[1],b[1])<=c[1]<=max(a[1],b[1])
def touch(a,b,c,d):
    if max(a[0],b[0])<min(c[0],d[0]) or max(c[0],d[0])<min(a[0],b[0]) or max(a[1],b[1])<min(c[1],d[1]) or max(c[1],d[1])<min(a[1],b[1]):return False
    z=orientation(a,b,c); w=orientation(a,b,d); x=orientation(c,d,a); y=orientation(c,d,b)
    return (z*w<0 and x*y<0) or (z==0 and on(a,b,c)) or (w==0 and on(a,b,d)) or (x==0 and on(c,d,a)) or (y==0 and on(c,d,b))
def measure(doc):
    if not isinstance(doc,dict) or set(doc)!={"unit","vertices"} or not isinstance(doc['unit'],str) or not re.fullmatch(r"[A-Za-z]{1,16}",doc['unit']):
        raise ValueError("expected unit label and vertices")
    rows=doc['vertices']
    if not isinstance(rows,list) or not 3<=len(rows)<=256:
        raise ValueError("expected 3–256 vertices without duplicate closure")
    pts=[]
    for row in rows:
        if not isinstance(row,list) or len(row)!=2:raise ValueError("expected x,y pair")
        pts.append(tuple(map(value,row)))
    if len(set(pts))!=len(pts):raise ValueError("duplicate vertex")
    n=len(pts);edges=list(zip(pts,pts[1:]+pts[:1]))
    for i,(a,b) in enumerate(edges):
        c=pts[(i+2)%n]
        if not orientation(a,b,c) and (on(a,b,c) or on(b,c,a)):
            raise ValueError("adjacent edges overlap")
        for j in range(i+2,n):
            if i==0 and j==n-1:continue
            if touch(a,b,*edges[j]):raise ValueError("nonadjacent edges touch or intersect")
    signed2=mx=my=0
    for (x,y),(u,v) in edges:
        cross=x*v-u*y
        signed2+=cross
        mx+=(x+u)*cross;my+=(y+v)*cross
    if not signed2:raise ValueError("degenerate polygon")
    return dict(schema="athos.planar-sheet.v1",vertices=n,unit=doc['unit'],area_exact=str(abs(signed2)/2),
                centroid_exact=[str(mx/(3*signed2)),str(my/(3*signed2))],
                vertex_order="counterclockwise" if signed2>0 else "clockwise")
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("polygon",type=Path);a=p.parse_args()
    try:
        with a.polygon.open('rb') as f:raw=f.read((64<<10)+1)
        if len(raw)>64<<10:raise ValueError("input exceeds 64 KiB")
        r=measure(json.loads(raw.decode('utf-8'),object_pairs_hook=unique));r['input_sha256']=hashlib.sha256(raw).hexdigest()
    except (ValueError,OSError,RecursionError) as e:
        print(f"Cannot measure polygon: {e}",file=sys.stderr);return 2
    print(json.dumps(r,indent=2,sort_keys=True))
    return 0
if __name__=='__main__':sys.exit(main())
