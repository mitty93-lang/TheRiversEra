"""Exact coverage multiplicity moments of three simple planar drawing regions."""
import argparse,json
from fractions import Fraction as F
from pathlib import Path
from planar import unique
from planar_region_overlap import region,intersection
from planar_concave_overlap import report
from planar_union import raw
from planar_intersection import clip
def add(*rows):return tuple(map(sum,zip(*rows)))
def scale(a,k):return tuple(x*k for x in a)
def triple(p,q,r):
    z=[F(0)]*6
    for a,x in p:
        for b,y in q:
            xy=clip(x,y)
            if raw(xy)[0]==0:continue
            for c,v in r:
                z=[i+a*b*c*j for i,j in zip(z,raw(clip(xy,v)))]
    return tuple(z)
def solve(d):
    if type(d)is not dict or set(d)!={"regions"} or type(d["regions"])is not list or len(d["regions"])!=3:raise ValueError("exactly three regions required")
    rs=d["regions"];unit=rs[0]["unit"]
    if any(r["unit"]!=unit or sum(map(len,[r["outer"],*r["holes"]]))>24 for r in rs):raise ValueError("shared units, up to 24 vertices each")
    (p,a),(q,b),(r,c)=map(region,rs)
    ab,ac,bc=intersection(p,q),intersection(p,r),intersection(q,r)
    t=triple(p,q,r)
    if t!=triple(r,q,p):raise ArithmeticError("triple intersection invariant")
    s1=add(a,b,c);s2=add(ab,ac,bc)
    one=add(s1,scale(s2,-2),scale(t,3));two=add(s2,scale(t,-3));three=t
    u=add(one,two,three)
    if any(x[0]<0 or (x[0]==0 and any(x)) for x in (one,two,three)) or add(one,scale(two,2),scale(three,3))!=s1:raise ArithmeticError("coverage conservation failed")
    return {"schema":"athos.planar-three-coverage.v1","unit":unit,"exactly_one":report(one),"exactly_two":report(two),"exactly_three":report(three),"union":report(u)}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(65537)
        if len(b)>65536:raise ValueError("oversize")
        print(json.dumps(solve(json.loads(b,object_pairs_hook=unique)),indent=2,sort_keys=True))
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
