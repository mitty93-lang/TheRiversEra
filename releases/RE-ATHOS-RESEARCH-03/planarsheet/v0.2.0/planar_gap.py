"""Exact squared Euclidean separation and witness for two convex planar polygons."""
import argparse,json
from fractions import Fraction as F
from pathlib import Path
from planar import unique,orientation
from planar_intersection import checked,clip,moments
def dist(x,y):return sum((a-b)**2 for a,b in zip(x,y))
def nearest(x,a,b):
    v=(b[0]-a[0],b[1]-a[1]);w=(x[0]-a[0],x[1]-a[1]);den=v[0]**2+v[1]**2
    if not den:raise ValueError("repeated edge endpoint")
    t=min(F(1),max(F(0),(v[0]*w[0]+v[1]*w[1])/den))
    return (a[0]+t*v[0],a[1]+t*v[1])
def solve(d):
    if type(d)is not dict or set(d)!={"first","second"} or d["first"]["unit"]!=d["second"]["unit"]:raise ValueError("shared unit required")
    p,_=checked(d["first"]);q,_=checked(d["second"]);r=clip(p,q);s,_=moments(r)
    if r:
        x=y=min(r);d2=F(0);kind="overlap" if s else "boundary"
    else:
        candidates=[]
        for x in p:
            for a,b in zip(q,q[1:]+q[:1]):
                y=nearest(x,a,b);candidates.append((dist(x,y),x,y))
        for y in q:
            for a,b in zip(p,p[1:]+p[:1]):
                x=nearest(y,a,b);candidates.append((dist(x,y),x,y))
        d2,x,y=min(candidates);kind="separated"
        if d2<=0:raise ArithmeticError("intersection/separation invariant")
    if any(orientation(a,b,x)<0 for a,b in zip(p,p[1:]+p[:1])) or any(orientation(a,b,y)<0 for a,b in zip(q,q[1:]+q[:1])):raise ArithmeticError("witness outside convex region")
    # A separating vector for the closest pair supports both convex sets.
    v=(y[0]-x[0],y[1]-x[1])
    if any(sum(v[i]*(z[i]-x[i]) for i in (0,1))>0 for z in p) or any(sum(v[i]*(z[i]-y[i]) for i in (0,1))<0 for z in q):raise ArithmeticError("supporting witness invariant")
    return {"schema":"athos.planar-gap.v1","unit":d["first"]["unit"],"distance_squared":str(d2),"first_witness":list(map(str,x)),"second_witness":list(map(str,y)),"contact":kind}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(65537)
        if len(b)>65536:raise ValueError("oversize")
        print(json.dumps(solve(json.loads(b,object_pairs_hook=unique)),indent=2,sort_keys=True))
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
