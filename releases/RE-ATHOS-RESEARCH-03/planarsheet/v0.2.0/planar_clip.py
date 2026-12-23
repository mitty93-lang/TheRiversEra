"""Clip a convex polygon by explicit planar half-planes with exact rational coordinates."""
import argparse,json
from fractions import Fraction as F
from pathlib import Path
from planar import measure,value,orientation,unique
def solve(d):
    if type(d)is not dict or set(d)!={"polygon","halfplanes"}:raise ValueError("invalid worksheet")
    p=d["polygon"];base=measure(p);pts=[tuple(map(value,r)) for r in p["vertices"]];n=len(pts)
    sign=1 if base["vertex_order"]=="counterclockwise" else -1
    if any(sign*orientation(pts[i],pts[(i+1)%n],pts[(i+2)%n])<0 for i in range(n)):raise ValueError("convex polygon required")
    hs=d["halfplanes"]
    if type(hs)is not list or len(hs)>32:raise ValueError("half-plane limit")
    for h in hs:
        if type(h)is not list or len(h)!=3:raise ValueError("expected a,b,c")
        a,b,c=map(value,h)
        if a==b==0:raise ValueError("zero normal")
        def f(p):return a*p[0]+b*p[1]-c
        out=[]
        for x,y in zip(pts,pts[1:]+pts[:1]):
            dx,dy=f(x),f(y)
            if dx*dy<0:
                t=dx/(dx-dy);out.append((x[0]+t*(y[0]-x[0]),x[1]+t*(y[1]-x[1])))
            if dy<=0:out.append(y)
        pts=[]
        for v in out:
            if not pts or pts[-1]!=v:pts.append(v)
        if len(pts)>1 and pts[0]==pts[-1]:pts.pop()
    s=mx=my=F(0)
    for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1]):
        cross=x*v-u*y;s+=cross;mx+=(x+u)*cross;my+=(y+v)*cross
    return {"schema":"athos.planar-clip.v1","unit":p["unit"],"area_exact":str(abs(s)/2),"centroid_exact":[str(mx/(3*s)),str(my/(3*s))] if s else None,"vertices":[list(map(str,q)) for q in pts],"dimension":"area" if s else "boundary-only" if pts else "empty"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(65537)
        if len(b)>65536:raise ValueError("oversize")
        print(json.dumps(solve(json.loads(b,object_pairs_hook=unique)),indent=2,sort_keys=True))
    except (OSError,ValueError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
