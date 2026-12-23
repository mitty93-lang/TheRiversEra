"""Certified boundary-length bounds for flat drawing regions with holes."""
import argparse,json
from pathlib import Path
from fractions import Fraction as F
from planar import value,unique
from planar_holes import solve as region
from planar_spread import sqrt_bounds
def solve(d):
    if type(d)is not dict or set(d)!={"region","decimal_digits"} or type(d["decimal_digits"]) is not int or not 1<=d["decimal_digits"]<=100:raise ValueError("one to 100 decimal digits required")
    q=region(d["region"]);digits=d["decimal_digits"];a=F(q["area_exact"]);parts=[]
    for i,ring in enumerate([d["region"]["outer"],*d["region"]["holes"]]):
        p=[tuple(map(value,v)) for v in ring];lo=hi=F(0)
        for x,y in zip(p,p[1:]+p[:1]):
            l,h=sqrt_bounds(sum((u-v)**2 for u,v in zip(x,y)),digits);lo+=l;hi+=h
        parts.append((lo,hi))
    lo=sum(x[0] for x in parts);hi=sum(x[1] for x in parts)
    if lo<=0 or hi<lo:raise ArithmeticError("boundary length invariant")
    return {"schema":"athos.planar-boundary-length.v1","unit":q["unit"],"area":str(a),"outer_length_interval":list(map(str,parts[0])),"hole_length_intervals":[list(map(str,x)) for x in parts[1:]],"total_length_interval":[str(lo),str(hi)],"area_over_total_length_squared_interval":[str(a/hi**2),str(a/lo**2)],"decimal_digits_per_edge":digits}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(65537)
        if len(b)>65536:raise ValueError("oversize")
        print(json.dumps(solve(json.loads(b,object_pairs_hook=unique)),indent=2,sort_keys=True))
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
