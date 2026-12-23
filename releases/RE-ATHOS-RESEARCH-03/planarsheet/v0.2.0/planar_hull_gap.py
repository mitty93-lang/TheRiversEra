"""Exact convex-enclosure area and missing-region moments for flat drawing patterns."""
import argparse,json
from pathlib import Path
from fractions import Fraction as F
from planar import value,unique
from planar_holes import solve as region
from planar_minkowski import hull
from planar_union import raw
from planar_concave_overlap import report
from planar_spread import sqrt_bounds
def solve(d):
    if type(d)is not dict or set(d)!={"region","decimal_digits"} or type(d["decimal_digits"])is not int or not 1<=d["decimal_digits"]<=100:raise ValueError("invalid worksheet")
    r=region(d["region"]);pts=[tuple(map(value,v)) for v in d["region"]["outer"]];h=hull(pts)
    a=F(r["area_exact"]);x,y=map(F,r["centroid_exact"]);m=(a,a*x,a*y,*map(F,r["raw_x2_y2_xy"]))
    u=raw(h);g=tuple(i-j for i,j in zip(u,m))
    if g[0]<0 or (g[0]==0 and any(g)):raise ArithmeticError("enclosure conservation")
    lo=hi=F(0)
    for p,q in zip(h,h[1:]+h[:1]):
        l,k=sqrt_bounds(sum((v-w)**2 for v,w in zip(p,q)),d["decimal_digits"]);lo+=l;hi+=k
    return {"schema":"athos.planar-hull-gap.v1","unit":r["unit"],"region":report(m),"convex_enclosure":report(u),"enclosure_minus_region":report(g),"region_fraction":str(a/u[0]),"hull_vertices":[list(map(str,v)) for v in h],"hull_boundary_interval":[str(lo),str(hi)]}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(65537)
        if len(b)>65536:raise ValueError("oversize")
        print(json.dumps(solve(json.loads(b,object_pairs_hook=unique)),indent=2,sort_keys=True))
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
