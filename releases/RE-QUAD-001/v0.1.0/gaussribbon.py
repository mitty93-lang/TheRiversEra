"""Compare sampled Gauss–Legendre integration with exact polynomial integrals."""
import argparse
from fractions import Fraction as F
import json
import re
import math

def number(s):
    if not re.fullmatch(r"[+-]?(?:[0-9]{1,12}(?:\.[0-9]{1,12})?|\.[0-9]{1,12})", s):
        raise ValueError("use a decimal with up to 12 places on either side of the point")
    return F(s)

def evaluate(a,b,c,k):
    if not a<b or not 1<=k<=200 or not 1<=len(c)<=21:
        raise ValueError("need increasing bounds, 1–200 panels, and 1–21 coefficients")
    # Evaluate coefficients on a unit panel via affine polynomial expansion.
    # Exact Legendre moments are rational: the odd powers cancel by symmetry.
    width=(b-a)/k
    exact=sum((v*(b**(n+1)-a**(n+1))/(n+1) for n,v in enumerate(c)),F(0))
    q=F(0)
    h=width/2
    for j in range(k):
        mid=a+(j+F(1,2))*width
        moments=[F(2),F(0)]+[F(10,9)*F(3,5)**(n//2) if n%2==0 else F(0) for n in range(2,len(c))]
        q+=h*sum(v*sum(math.comb(n,m)*mid**(n-m)*h**m*moments[m] for m in range(0,n+1,2)) for n,v in enumerate(c))
    return {"bounds":[str(a),str(b)],"panels":k,"quadrature":str(q),
            "analytic_integral":str(exact),"signed_error":str(q-exact),
            "absolute_error":str(abs(q-exact))}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("left");p.add_argument("right");p.add_argument("coefficients",help="comma-separated ascending powers, e.g. 0,0,1")
    p.add_argument("--panels",type=int,default=1)
    x=p.parse_args()
    try:
        if len(x.coefficients)>600: raise ValueError("coefficient list exceeds 600 characters")
        print(json.dumps(evaluate(number(x.left),number(x.right),[number(i) for i in x.coefficients.split(",")],x.panels),sort_keys=True,indent=2))
    except ValueError as e: p.error(str(e))

if __name__=="__main__":
    main()
