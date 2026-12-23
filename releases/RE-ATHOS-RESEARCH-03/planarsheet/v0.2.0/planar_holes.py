"""Exact area and second moments of simple planar regions with disjoint interior holes."""
import argparse,json
from pathlib import Path
from fractions import Fraction as F
from planar import measure,value,unique,touch,orientation,on
from planar_moments import moments
def edges(r):return zip(r,r[1:]+r[:1])
def contains(r,p):
    inside=False
    x,y=p
    for a,b in edges(r):
        if orientation(a,b,p)==0 and on(a,b,p):return False
        if (a[1]>y)!=(b[1]>y):
            cross=a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1])
            if cross>x:inside=not inside
    return inside
def intersects(a,b):return any(touch(p,q,r,s) for p,q in edges(a) for r,s in edges(b))
def solve(d):
    if type(d)is not dict or set(d)!={"unit","outer","holes"} or type(d["holes"])is not list or len(d["holes"])>32:raise ValueError("invalid region")
    raw=[d["outer"]]+d["holes"]
    if any(type(r)is not list for r in raw) or sum(map(len,raw))>512:raise ValueError("region vertex limit")
    rings=[];parts=[]
    for r in raw:
        parts.append(moments({"unit":d["unit"],"vertices":r}));rings.append([tuple(map(value,p)) for p in r])
    outer=rings[0]
    for i,h in enumerate(rings[1:],1):
        if intersects(outer,h) or not contains(outer,h[0]):raise ValueError("hole not strictly interior")
        for g in rings[1:i]:
            if intersects(h,g) or contains(h,g[0]) or contains(g,h[0]):raise ValueError("overlapping or nested holes")
    a=mx=my=xx=yy=xy=F(0)
    for i,r in enumerate(parts):
        w=F(r["area_exact"])*(1 if i==0 else -1);cx,cy=map(F,r["centroid_exact"]);u,v,t=map(F,r["raw_x2_y2_xy"]);sign=1 if i==0 else -1
        a+=w;mx+=w*cx;my+=w*cy;xx+=sign*u;yy+=sign*v;xy+=sign*t
    if a<=0:raise ArithmeticError("nonpositive area")
    cx,cy=mx/a,my/a;central=(xx-mx*cx,yy-my*cy,xy-mx*cy)
    if central[0]<=0 or central[1]<=0 or central[0]*central[1]<=central[2]**2:raise ArithmeticError("invalid region moments")
    return {"schema":"athos.planar-holes.v1","unit":d["unit"],"hole_count":len(rings)-1,"area_exact":str(a),"centroid_exact":[str(cx),str(cy)],"raw_x2_y2_xy":list(map(str,(xx,yy,xy))),"central_x2_y2_xy":list(map(str,central))}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(65537)
        if len(b)>65536:raise ValueError("oversize")
        print(json.dumps(solve(json.loads(b,object_pairs_hook=unique)),indent=2,sort_keys=True))
    except (OSError,ValueError,ArithmeticError,RecursionError,TypeError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
