"""Exact intersection and union-area comparison of two convex planar polygons."""
import argparse,json
from fractions import Fraction as F
from pathlib import Path
from planar import measure,value,orientation,unique
def checked(p):
    r=measure(p);pts=[tuple(map(value,v)) for v in p["vertices"]]
    if r["vertex_order"]=="clockwise":pts.reverse()
    n=len(pts)
    if any(orientation(pts[i],pts[(i+1)%n],pts[(i+2)%n])<0 for i in range(n)):raise ValueError("convex polygon required")
    return pts,F(r["area_exact"])
def clip(p,q):
    for a,b in zip(q,q[1:]+q[:1]):
        out=[]
        for x,y in zip(p,p[1:]+p[:1]):
            dx,dy=orientation(a,b,x),orientation(a,b,y)
            if dx*dy<0:
                t=dx/(dx-dy);out.append((x[0]+(y[0]-x[0])*t,x[1]+(y[1]-x[1])*t))
            if dy>=0:out.append(y)
        p=[]
        for x in out:
            if not p or p[-1]!=x:p.append(x)
        if len(p)>1 and p[0]==p[-1]:p.pop()
    return p
def moments(p):
    s=xm=ym=F(0)
    for (x,y),(u,v) in zip(p,p[1:]+p[:1]):
        c=x*v-u*y;s+=c;xm+=(x+u)*c;ym+=(y+v)*c
    return abs(s)/2,None if not s else [xm/(3*s),ym/(3*s)]
def solve(d):
    if type(d)is not dict or set(d)!={"first","second"} or d["first"]["unit"]!=d["second"]["unit"]:raise ValueError("two polygons with shared unit required")
    p,a=checked(d["first"]);q,b=checked(d["second"]);r=clip(p,q);s,c=moments(r)
    if moments(clip(q,p))!=(s,c) or not 0<=s<=min(a,b):raise ArithmeticError("intersection invariant")
    u=a+b-s;return {"schema":"athos.planar-intersection.v1","unit":d["first"]["unit"],"intersection_area":str(s),"union_area":str(u),"intersection_over_union":str(s/u),"intersection_centroid":None if c is None else list(map(str,c)),"intersection_vertices":[list(map(str,x)) for x in r],"contact":"area" if s else "boundary" if r else "none"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(65537)
        if len(b)>65536:raise ValueError("oversize")
        print(json.dumps(solve(json.loads(b,object_pairs_hook=unique)),indent=2,sort_keys=True))
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
