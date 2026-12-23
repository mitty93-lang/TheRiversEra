"""Exact nonoverlapping triangular partition of a bounded simple planar polygon."""
import argparse,json
from fractions import Fraction as F
from pathlib import Path
from planar import measure,value,orientation,unique,on
from planar_union import raw
from planar_intersection import clip,moments
def in_triangle(p,a,b,c):
    return min(orientation(a,b,p),orientation(b,c,p),orientation(c,a,p))>=0
def prune(p):
    p=list(p)
    while len(p)>3:
        for i,b in enumerate(p):
            a=p[i-1];c=p[(i+1)%len(p)]
            if orientation(a,b,c)==0 and on(a,c,b):p.pop(i);break
        else:break
    return p
def solve(d):
    base=measure(d);p=[tuple(map(value,v)) for v in d["vertices"]]
    if len(p)>96:raise ValueError("partition workload limit is 96 vertices")
    if base["vertex_order"]=="clockwise":p.reverse()
    original=p[:];p=prune(p);tri=[]
    while len(p)>3:
        for i,b in enumerate(p):
            a=p[i-1];c=p[(i+1)%len(p)]
            if orientation(a,b,c)<=0:continue
            if any(in_triangle(x,a,b,c) for x in p if x not in (a,b,c)):continue
            tri.append([a,b,c]);p.pop(i);p=prune(p);break
        else:raise ArithmeticError("no eligible ear; invalid partition")
    if orientation(*p)<=0:raise ArithmeticError("nonpositive final triangle")
    tri.append(p)
    total=tuple(sum(x[i] for x in map(raw,tri)) for i in range(6))
    if total!=raw(original):raise ArithmeticError("partition moment conservation mismatch")
    for i,t in enumerate(tri):
        for u in tri[:i]:
            if moments(clip(t,u))[0]!=0:raise ArithmeticError("positive triangle overlap")
    a,mx,my,xx,yy,xy=total
    return {"schema":"athos.planar-partition.v1","unit":d["unit"],"area":str(a),"centroid":[str(mx/a),str(my/a)],
            "raw_x2_y2_xy":list(map(str,(xx,yy,xy))),"triangles":[{"vertices":[list(map(str,x)) for x in t],"area":str(raw(t)[0])} for t in tri]}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(65537)
        if len(b)>65536:raise ValueError("oversize")
        print(json.dumps(solve(json.loads(b,object_pairs_hook=unique)),indent=2,sort_keys=True))
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
