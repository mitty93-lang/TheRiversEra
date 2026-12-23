"""Exact intersection and union moments of two planar regions with interior holes."""
import argparse,json
from fractions import Fraction as F
from pathlib import Path
from planar import unique
from planar_holes import solve as validate
from planar_concave_overlap import triangles,total,report
from planar_union import raw
from planar_intersection import clip
def region(d):
    a=validate(d);rings=[d["outer"],*d["holes"]]
    if sum(map(len,rings))>64:raise ValueError("64 vertices per region limit")
    parts=[]
    for i,r in enumerate(rings):
        parts.extend((1 if i==0 else -1,t) for t in triangles({"unit":d["unit"],"vertices":r}))
    def signed():
        for sign,p in parts:yield tuple(sign*x for x in raw(p))
    sums=tuple(map(sum,zip(*signed())))
    area=F(a["area_exact"]);cx,cy=map(F,a["centroid_exact"])
    if sums!=(area,area*cx,area*cy,*map(F,a["raw_x2_y2_xy"])):raise ArithmeticError("region partition invariant")
    return parts,sums
def intersection(p,q):
    z=[F(0)]*6
    for a,x in p:
        for b,y in q:
            z=[i+a*b*j for i,j in zip(z,raw(clip(x,y)))]
    return tuple(z)
def solve(d):
    if type(d)is not dict or set(d)!={"first","second"} or d["first"]["unit"]!=d["second"]["unit"]:raise ValueError("two regions with shared units required")
    p,a=region(d["first"]);q,b=region(d["second"])
    o=intersection(p,q)
    if o!=intersection(q,p) or not 0<=o[0]<=min(a[0],b[0]) or (o[0]==0 and any(o)):raise ArithmeticError("intersection invariant")
    u=tuple(x+y-z for x,y,z in zip(a,b,o))
    return {"schema":"athos.planar-region-overlap.v1","unit":d["first"]["unit"],"overlap":report(o),"union":report(u),"intersection_over_union":str(o[0]/u[0]),"signed_triangle_pairs":len(p)*len(q)}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(65537)
        if len(b)>65536:raise ValueError("oversize")
        print(json.dumps(solve(json.loads(b,object_pairs_hook=unique)),indent=2,sort_keys=True))
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
