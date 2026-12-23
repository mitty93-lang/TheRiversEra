"""Exact Minkowski sum of two convex planar sets, with area and centroid."""
import argparse,json
from pathlib import Path
from planar import orientation,unique
from planar_intersection import checked,moments
def hull(pts):
    pts=sorted(set(pts))
    def chain(rows):
        out=[]
        for x in rows:
            while len(out)>1 and orientation(out[-2],out[-1],x)<=0:out.pop()
            out.append(x)
        return out
    return chain(pts)[:-1]+chain(pts[::-1])[:-1]
def support(p,v):return max(x[0]*v[0]+x[1]*v[1] for x in p)
def solve(d):
    if type(d)is not dict or set(d)!={"first","second"} or d["first"]["unit"]!=d["second"]["unit"]:raise ValueError("shared unit required")
    p,_=checked(d["first"]);q,_=checked(d["second"])
    if len(p)*len(q)>16384:raise ValueError("pair workload exceeded")
    h=hull([(x+u,y+v) for x,y in p for u,v in q])
    a,c=moments(h)
    if a<=0:raise ArithmeticError("degenerate sum")
    for shape in (p,q,h):
        for (x,y),(u,v) in zip(shape,shape[1:]+shape[:1]):
            n=(v-y,x-u)
            if support(h,n)!=support(p,n)+support(q,n):raise ArithmeticError("support identity mismatch")
    return {"schema":"athos.planar-minkowski.v1","unit":d["first"]["unit"],"area":str(a),"centroid":list(map(str,c)),"vertices":[list(map(str,x)) for x in h]}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(65537)
        if len(b)>65536:raise ValueError("oversize")
        print(json.dumps(solve(json.loads(b,object_pairs_hook=unique)),indent=2,sort_keys=True))
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
