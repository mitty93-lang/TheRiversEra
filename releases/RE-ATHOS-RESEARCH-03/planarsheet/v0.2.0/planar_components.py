"""Combine exact moments of separated planar components with interior holes."""
import argparse,json
from fractions import Fraction as F
from pathlib import Path
from planar import value,unique
from planar_holes import solve as region,contains,intersects
def solve(d):
    if type(d)is not dict or set(d)!={"unit","components"} or type(d["components"])is not list or not 1<=len(d["components"])<=32:raise ValueError("invalid worksheet")
    outlines=[];parts=[];count=0
    for c in d["components"]:
        if type(c)is not dict or set(c)!={"outer","holes"}:raise ValueError("invalid component")
        r=region({"unit":d["unit"],**c});outer=[tuple(map(value,p)) for p in c["outer"]]
        count+=len(outer)+sum(map(len,c["holes"]))
        if count>1024:raise ValueError("vertex limit")
        for prior in outlines:
            if intersects(outer,prior) or contains(outer,prior[0]) or contains(prior,outer[0]):raise ValueError("outer boundaries must be separated")
        outlines.append(outer);parts.append(r)
    a=mx=my=xx=yy=xy=F(0)
    for r in parts:
        w=F(r["area_exact"]);u,v=map(F,r["centroid_exact"]);p,q,z=map(F,r["raw_x2_y2_xy"])
        a+=w;mx+=w*u;my+=w*v;xx+=p;yy+=q;xy+=z
    cx,cy=mx/a,my/a;cent=(xx-mx*cx,yy-my*cy,xy-mx*cy)
    return {"schema":"athos.planar-components.v1","unit":d["unit"],"component_count":len(parts),"area_exact":str(a),"centroid_exact":[str(cx),str(cy)],"raw_x2_y2_xy":list(map(str,(xx,yy,xy))),"central_x2_y2_xy":list(map(str,cent)),"component_areas":[x["area_exact"] for x in parts]}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(65537)
        if len(b)>65536:raise ValueError("oversize")
        print(json.dumps(solve(json.loads(b,object_pairs_hook=unique)),indent=2,sort_keys=True))
    except (OSError,ValueError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
