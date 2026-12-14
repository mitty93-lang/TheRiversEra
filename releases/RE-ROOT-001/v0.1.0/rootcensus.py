"""Exact real-root counting. Adam Joseph Rivers, Synthicsoft Labs LLC."""
import argparse
from fractions import Fraction as F
import json
import re

def trim(p):
    p=list(p)
    while p and not p[0]: p.pop(0)
    return p

def remainder(a,b):
    a=trim(a)
    while len(a)>=len(b):
        q=a[0]/b[0]
        for i,v in enumerate(b): a[i]-=q*v
        a=trim(a)
    return a

def evaluate(p,x):
    v=F(0)
    for k in p:v=v*x+k
    return v

def count(coeff,a,b):
    p=trim(map(F,coeff)); a,b=F(a),F(b)
    if not p or a>=b or not evaluate(p,a) or not evaluate(p,b):
        raise ValueError("require a nonzero polynomial, lower < upper, neither endpoint a root")
    seq=[p]
    q=[v*(len(p)-1-i) for i,v in enumerate(p[:-1])]
    while q:
        # Positive scaling preserves signs and limits coefficient growth.
        q=[v/abs(q[0]) for v in q]
        seq.append(q)
        q=[-v for v in remainder(seq[-2],q)]
    def sample(x):
        values=[evaluate(s,x) for s in seq]
        signs=[1 if v>0 else -1 if v<0 else 0 for v in values]
        nz=[v for v in signs if v]
        return signs,sum(u!=v for u,v in zip(nz,nz[1:]))
    sa,va=sample(a); sb,vb=sample(b)
    return {"distinct_open_interval_roots":va-vb,"lower_signs":sa,"upper_signs":sb,"lower_variations":va,"upper_variations":vb}

def number(s):
    if not re.fullmatch(r"[+-]?[0-9]{1,10}(?:[.][0-9]{1,10})?",s): raise ValueError("use bounded decimals")
    return F(s)

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("lower");p.add_argument("upper");p.add_argument("coefficients",nargs="+")
    a=p.parse_args()
    try:
        if len(a.coefficients)>25:raise ValueError("at most 25 coefficients")
        print(json.dumps(count(list(map(number,a.coefficients)),number(a.lower),number(a.upper)),indent=2))
    except (ValueError,ArithmeticError) as e:p.error(str(e))
if __name__=="__main__":main()
