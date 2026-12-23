"""Exact change of planar region area moments under nonsingular affine maps."""
import argparse,json
from pathlib import Path
from fractions import Fraction as F
from planar import value,unique
from planar_holes import solve as region
def solve(d):
    if type(d)is not dict or set(d)!={"region","matrix","translation"}:raise ValueError("invalid worksheet")
    m=d["matrix"];t=d["translation"]
    if type(m)is not list or len(m)!=2 or any(type(x)is not list or len(x)!=2 for x in m) or type(t)is not list or len(t)!=2:raise ValueError("two-dimensional map required")
    a,b=map(value,m[0]);c,e=map(value,m[1]);u,v=map(value,t);det=a*e-b*c
    if not det:raise ValueError("singular transform")
    r=region(d["region"]);area=F(r["area_exact"]);x,y=map(F,r["centroid_exact"]);xx,yy,xy=map(F,r["central_x2_y2_xy"])
    scale=abs(det);newarea=scale*area;cx=a*x+b*y+u;cy=c*x+e*y+v
    A=scale*(a*a*xx+2*a*b*xy+b*b*yy);B=scale*(c*c*xx+2*c*e*xy+e*e*yy);C=scale*(a*c*xx+(a*e+b*c)*xy+b*e*yy)
    if A*B-C*C!=scale**4*(xx*yy-xy*xy):raise ArithmeticError("moment determinant identity")
    return {"schema":"athos.planar-affine.v1","unit":r["unit"],"area_exact":str(newarea),"centroid_exact":[str(cx),str(cy)],"central_x2_y2_xy":list(map(str,(A,B,C))),"raw_x2_y2_xy":list(map(str,(A+newarea*cx*cx,B+newarea*cy*cy,C+newarea*cx*cy))),"determinant":str(det),"orientation_reversed":det<0}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(65537)
        if len(b)>65536:raise ValueError("oversize")
        print(json.dumps(solve(json.loads(b,object_pairs_hook=unique)),indent=2,sort_keys=True))
    except (ValueError,TypeError,OSError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
