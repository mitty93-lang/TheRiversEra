"""Evaluate the uncertainty of an affine measurement with exact rational covariance."""
import argparse
from decimal import Decimal, localcontext
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import sys
from math import isqrt

def rational(value):
    if not isinstance(value,str) or not re.fullmatch(r'-?[0-9]{1,20}(?:\.[0-9]{1,12})?',value):
        raise ValueError("numeric inputs must be bounded decimal strings")
    return Fraction(value)

def fields(row,names):
    if not isinstance(row,dict) or set(row)!=set(names.split()):
        raise ValueError("unexpected object keys")

def unique(pairs):
    result={}
    for k,v in pairs:
        if k in result: raise ValueError("duplicate JSON key")
        result[k]=v
    return result

def psd(a):
    # Unpivoted exact Schur complements: zero pivots require a zero residual column.
    n=len(a)
    m=[row[:] for row in a]
    rank=0
    for i in range(n):
        d=m[i][i]
        if d<0 or (not d and any(m[j][i] for j in range(i+1,n))):
            raise ValueError("covariance matrix is not positive semidefinite")
        if not d: continue
        rank+=1
        for j in range(i+1,n):
            for k in range(j,n):
                m[k][j]-=m[k][i]*m[j][i]/d
                m[j][k]=m[k][j]
    return rank

def printable(x):
    return str(x)

def sqrt_repr(x):
    p,q=isqrt(x.numerator),isqrt(x.denominator)
    if p*p==x.numerator and q*q==x.denominator:
        return {"exact_fraction":str(Fraction(p,q))}
    with localcontext() as ctx:
        ctx.prec=28
        return {"decimal_approximation":str((Decimal(x.numerator)/x.denominator).sqrt())}

def evaluate(doc):
    fields(doc,"output_unit offset inputs covariance")
    unit=doc["output_unit"]
    if not isinstance(unit,str) or not re.fullmatch(r"[A-Za-z0-9_/.*^%-]{1,32}",unit):
        raise ValueError("invalid output unit")
    ins=doc["inputs"]
    if not isinstance(ins,list) or not 1<=len(ins)<=24:
        raise ValueError("require 1–24 inputs")
    n=len(ins)
    names,values,coef=[],[],[]
    for row in ins:
        fields(row,"name value sensitivity")
        name=row["name"]
        if not isinstance(name,str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,49}",name) or name in names:
            raise ValueError("invalid or duplicate input name")
        names.append(name);values.append(rational(row["value"]));coef.append(rational(row["sensitivity"]))
    a=doc["covariance"]
    if not isinstance(a,list) or len(a)!=n or any(not isinstance(r,list) or len(r)!=n for r in a):
        raise ValueError("covariance dimensions do not match inputs")
    a=[[rational(x) for x in row] for row in a]
    if any(a[i][j]!=a[j][i] for i in range(n) for j in range(i)):
        raise ValueError("covariance matrix is not symmetric")
    rank=psd(a)
    diag=[coef[i]**2*a[i][i] for i in range(n)]
    pairs=[(i,j,2*coef[i]*coef[j]*a[i][j]) for i in range(n) for j in range(i+1,n)]
    cross=sum((v for _,_,v in pairs),Fraction(0))
    independent=sum(diag,Fraction(0))
    total=independent+cross
    return dict(schema="athos.covariance-workbench.v1",output_unit=unit,estimate_exact=printable(rational(doc["offset"])+sum(c*x for c,x in zip(coef,values))),
                covariance_rank=rank,variance_exact=printable(total),standard_uncertainty=sqrt_repr(total),
                diagonal_variance_exact=printable(independent),cross_variance_exact=printable(cross),
                diagonal_terms={name:printable(t) for name,t in zip(names,diag)},
                cross_terms=[{"inputs":[names[i],names[j]],"variance_exact":printable(v)} for i,j,v in pairs if v])

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("budget",type=Path)
    a=p.parse_args()
    try:
        with a.budget.open("rb") as f: raw=f.read(1+(1<<20))
        if len(raw)>(1<<20):raise ValueError("budget exceeds 1 MiB")
        result=evaluate(json.loads(raw.decode("utf-8"),object_pairs_hook=unique))
        result["input_sha256"]=hashlib.sha256(raw).hexdigest()
    except (ValueError, OSError, RecursionError) as e:
        print(f"Budget rejected: {e}",file=sys.stderr);return 2
    print(json.dumps(result,indent=2,sort_keys=True))
    return 0

if __name__=="__main__":
    sys.exit(main())
