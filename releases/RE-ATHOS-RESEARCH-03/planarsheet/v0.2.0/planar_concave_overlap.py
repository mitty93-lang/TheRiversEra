"""Exact overlap and union area moments of two simple planar drawing regions."""
import argparse,json
from fractions import Fraction as F
from pathlib import Path
from planar import unique
from planar_partition import solve as partition
from planar_intersection import clip
from planar_union import raw
def triangles(doc):
    if len(doc["vertices"])>48:raise ValueError("48 vertices per region limit")
    return [[tuple(map(F,v)) for v in t["vertices"]] for t in partition(doc)["triangles"]]
def total(ps):
    r=[F(0)]*6
    for p in ps:
        r=[a+b for a,b in zip(r,raw(p))]
    return tuple(r)
def report(r):
    a,x,y,xx,yy,xy=r
    return {"area":str(a),"centroid":None if not a else [str(x/a),str(y/a)],"raw_x2_y2_xy":list(map(str,(xx,yy,xy)))}
def solve(d):
    if type(d)is not dict or set(d)!={"first","second"} or d["first"]["unit"]!=d["second"]["unit"]:raise ValueError("two regions with shared unit required")
    p,q=triangles(d["first"]),triangles(d["second"])
    a,b=total(p),total(q)
    z=total(clip(x,y) for x in p for y in q)
    if z!=total(clip(y,x) for x in p for y in q) or not 0<=z[0]<=min(a[0],b[0]):raise ArithmeticError("overlap invariant")
    u=tuple(x+y-v for x,y,v in zip(a,b,z))
    return {"schema":"athos.planar-concave-overlap.v1","unit":d["first"]["unit"],"overlap":report(z),"union":report(u),"intersection_over_union":str(z[0]/u[0]),"triangle_pairs":len(p)*len(q)}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(65537)
        if len(b)>65536:raise ValueError("oversize")
        print(json.dumps(solve(json.loads(b,object_pairs_hook=unique)),indent=2,sort_keys=True))
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
