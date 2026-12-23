"""Exact squared Hausdorff discrepancy between two filled convex polygons."""
import argparse,json
from fractions import Fraction as F
from pathlib import Path
from planar import unique,orientation
from planar_intersection import checked
from planar_gap import nearest,dist
def point_to_polygon(x,q):
    edges=list(zip(q,q[1:]+q[:1]))
    if all(orientation(a,b,x)>=0 for a,b in edges):return F(0),x
    d,y=min((dist(x,y),y) for a,b in edges for y in [nearest(x,a,b)])
    v=(x[0]-y[0],x[1]-y[1])
    if any(sum(v[i]*(z[i]-y[i]) for i in (0,1))>0 for z in q):raise ArithmeticError("projection witness invariant")
    return d,y
def directed(p,q):
    d,x,y=max((d,x,y) for x in p for d,y in [point_to_polygon(x,q)])
    return {"distance_squared":str(d),"source_witness":list(map(str,x)),"target_projection":list(map(str,y))}
def solve(d):
    if type(d)is not dict or set(d)!={"first","second"} or d["first"]["unit"]!=d["second"]["unit"]:raise ValueError("shared unit required")
    p,_=checked(d["first"]);q,_=checked(d["second"])
    a,b=directed(p,q),directed(q,p)
    return {"schema":"athos.planar-hausdorff.v1","unit":d["first"]["unit"],"first_to_second":a,"second_to_first":b,"symmetric_distance_squared":str(max(F(a["distance_squared"]),F(b["distance_squared"])))}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(65537)
        if len(b)>65536:raise ValueError("oversize")
        print(json.dumps(solve(json.loads(b,object_pairs_hook=unique)),indent=2,sort_keys=True))
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
