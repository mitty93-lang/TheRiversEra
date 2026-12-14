"""Exact sample quantile comparison. Adam Joseph Rivers, Synthicsoft Labs LLC."""
import argparse
from fractions import Fraction as F
import json
import re

def number(x):
    if not re.fullmatch(r"[+-]?[0-9]{1,12}(?:[.][0-9]{1,12})?",x):
        raise ValueError("expected a bounded decimal")
    return F(x)

def compare(xs,p):
    if not xs or not 0<=p<=1:
        raise ValueError("need observations and a probability from zero through one")
    s=sorted(xs); n=len(s)
    rank=p*n
    nearest=max(1,-((-rank.numerator)//rank.denominator))
    def interpolated(h):
        if h<=1:return s[0]
        if h>=n:return s[-1]
        j=h.numerator//h.denominator
        return s[j-1]+(h-j)*(s[j]-s[j-1])
    return {"type_1":s[nearest-1],"type_7":interpolated(1+(n-1)*p),
            "type_8":interpolated((n+F(1,3))*p+F(1,3))}

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--p",required=True)
    a.add_argument("observations",nargs="+")
    v=a.parse_args()
    try:
        if len(v.observations)>10000: raise ValueError("at most 10000 observations")
        p=number(v.p)
        r=compare(list(map(number,v.observations)),p)
        print(json.dumps({"probability":str(p),**{k:str(x) for k,x in r.items()}},indent=2))
    except (ValueError,ArithmeticError) as e: a.error(str(e))
if __name__=="__main__": main()
