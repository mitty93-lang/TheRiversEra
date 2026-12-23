"""Certified principal-spread bounds for uniformly weighted flat drawing regions."""
import argparse,json,math
from pathlib import Path
from fractions import Fraction as F
from planar import unique
from planar_holes import solve as region
def sqrt_bounds(x,digits):
    if x<0:raise ValueError("negative radicand")
    scale=10**digits
    k=math.isqrt((x.numerator*scale*scale)//x.denominator)
    low=F(k,scale);high=low if low*low==x else F(k+1,scale)
    if not low*low<=x<=high*high:raise ArithmeticError("sqrt bracket invariant")
    return low,high
def solve(d):
    if type(d)is not dict or set(d)!={"region","decimal_digits"} or type(d["decimal_digits"]) is not int or not 1<=d["decimal_digits"]<=100:raise ValueError("one to 100 decimal digits required")
    q=region(d["region"]);a=F(q["area_exact"]);x,y,z=(F(v)/a for v in q["central_x2_y2_xy"])
    tr=x+y;det=x*y-z*z;delta=(x-y)**2+4*z*z
    lo,hi=sqrt_bounds(delta,d["decimal_digits"])
    bounds=([max(F(0),(tr-hi)/2),(tr-lo)/2],[(tr+lo)/2,(tr+hi)/2])
    if det<=0 or bounds[0][0]>bounds[0][1] or any(v[0]>v[1] for v in bounds):raise ArithmeticError("covariance invariant")
    return {"schema":"athos.planar-principal-spread.v1","unit":d["region"]["unit"],"area":str(a),"centroid":q["centroid_exact"],"covariance":[[str(x),str(z)],[str(z),str(y)]],"trace":str(tr),"determinant":str(det),"discriminant":str(delta),"principal_variance_intervals":[list(map(str,v)) for v in bounds],"decimal_digits":d["decimal_digits"],"isotropic":delta==0}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(65537)
        if len(b)>65536:raise ValueError("oversize")
        print(json.dumps(solve(json.loads(b,object_pairs_hook=unique)),indent=2,sort_keys=True))
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
