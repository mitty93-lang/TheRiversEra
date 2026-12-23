"""Exact area moments of the union of two convex planar polygons."""
import argparse,json
from fractions import Fraction as F
from pathlib import Path
from planar import unique
from planar_intersection import checked,clip
def raw(p):
    a=mx=my=xx=yy=xy=F(0)
    for (x,y),(u,v) in zip(p,p[1:]+p[:1]):
        c=x*v-u*y;a+=c;mx+=(x+u)*c;my+=(y+v)*c
        xx+=(x*x+x*u+u*u)*c;yy+=(y*y+y*v+v*v)*c
        xy+=(2*x*y+x*v+u*y+2*u*v)*c
    if not a:return (F(0),)*6
    sign=1 if a>0 else -1
    return tuple(sign*t/k for t,k in zip((a,mx,my,xx,yy,xy),(2,6,6,12,12,24)))
def solve(d):
    if type(d)is not dict or set(d)!={"first","second"} or d["first"]["unit"]!=d["second"]["unit"]:raise ValueError("two polygons with shared unit required")
    p,a=checked(d["first"]);q,b=checked(d["second"]);r=clip(p,q)
    x,y,z=raw(p),raw(q),raw(r)
    if z!=raw(clip(q,p)) or not 0<=z[0]<=min(a,b):raise ArithmeticError("intersection invariant")
    area,mx,my,xx,yy,xy=[i+j-k for i,j,k in zip(x,y,z)]
    if not area>0:raise ArithmeticError("nonpositive union")
    cx,cy=mx/area,my/area
    v=(xx-mx*cx,yy-my*cy,xy-mx*cy)
    if v[0]<=0 or v[1]<=0 or v[0]*v[1]<=v[2]**2:raise ArithmeticError("central moment invariant")
    return {"schema":"athos.planar-union-moments.v1","unit":d["first"]["unit"],
            "union_area":str(area),"overlap_area":str(z[0]),"union_centroid":[str(cx),str(cy)],
            "raw_x2_y2_xy":list(map(str,(xx,yy,xy))),"central_x2_y2_xy":list(map(str,v)),
            "normalized_covariance":[[str(v[0]/area),str(v[2]/area)],[str(v[2]/area),str(v[1]/area)]]}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(65537)
        if len(b)>65536:raise ValueError("oversize")
        print(json.dumps(solve(json.loads(b,object_pairs_hook=unique)),indent=2,sort_keys=True))
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
