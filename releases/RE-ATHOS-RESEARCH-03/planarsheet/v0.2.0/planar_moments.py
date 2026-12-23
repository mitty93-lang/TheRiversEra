"""Exact central second area moments of a simple planar polygon."""
import argparse,json
from fractions import Fraction as F
from pathlib import Path
from planar import measure,value,unique

def moments(doc):
    r=measure(doc)
    pts=[tuple(map(value,p)) for p in doc["vertices"]]
    xx=yy=xy=F(0)
    for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1]):
        c=x*v-u*y
        xx+=c*(x*x+x*u+u*u);yy+=c*(y*y+y*v+v*v);xy+=c*(2*x*y+x*v+u*y+2*u*v)
    sign=1 if r["vertex_order"]=="counterclockwise" else -1
    area=F(r["area_exact"]);cx,cy=map(F,r["centroid_exact"])
    xx=sign*xx/12;yy=sign*yy/12;xy=sign*xy/24
    central=(xx-area*cx*cx,yy-area*cy*cy,xy-area*cx*cy)
    if central[0]<=0 or central[1]<=0 or central[0]*central[1]<=central[2]**2:raise ArithmeticError("invalid central moments")
    return {**r,"schema":"athos.planar-moments.v1","raw_x2_y2_xy":list(map(str,(xx,yy,xy))),"central_x2_y2_xy":list(map(str,central)),"normalized_covariance":[[str(central[0]/area),str(central[2]/area)],[str(central[2]/area),str(central[1]/area)]]}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("input",type=Path);a=p.parse_args()
    try:
        with a.input.open("rb") as f:b=f.read(65537)
        if len(b)>65536:raise ValueError("oversize")
        print(json.dumps(moments(json.loads(b,object_pairs_hook=unique)),indent=2,sort_keys=True))
    except (OSError,ValueError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
