"""Fit and validate bounded polynomial calibration curves from traceable lab CSVs."""
import argparse,csv,hashlib,io,json,re
from decimal import Decimal,localcontext
from fractions import Fraction as F
from pathlib import Path

def num(s):
    if not re.fullmatch(r"[+-]?(?:[0-9]{1,15}(?:\.[0-9]{1,15})?|\.[0-9]{1,15})(?:[Ee][+-]?[0-9]{1,2})?",s):
        raise ValueError("invalid decimal input")
    v=F(s)
    if abs(v)>10**15:raise ValueError("input magnitude exceeds 10^15")
    return v

def solve(matrix, rhs):
    n=len(matrix)
    a=[list(matrix[i])+[F(int(i==j)) for j in range(n)]+[rhs[i]] for i in range(n)]
    for k in range(n):
        pick=max(range(k,n),key=lambda i:abs(a[i][k]))
        if not a[pick][k]:raise ValueError("rank-deficient fit: need more distinct predictor values")
        a[k],a[pick]=a[pick],a[k]
        pivot=a[k][k];a[k]=[v/pivot for v in a[k]]
        for j in range(n):
            if j==k or not a[j][k]:continue
            q=a[j][k];a[j]=[v-q*w for v,w in zip(a[j],a[k])]
    return [a[i][-1] for i in range(n)],[a[i][n+i] for i in range(n)]

def fmt(v,sqrt=False):
    with localcontext() as c:
        c.prec=54
        d=Decimal(v.numerator)/Decimal(v.denominator)
        return format(d.sqrt() if sqrt else d,".17g")

def predict(x,beta):
    v=F(0)
    for b in reversed(beta):v=v*x+b
    return v

def read(path):
    with Path(path).open("rb") as f:raw=f.read(1_000_001)
    if not 1<=len(raw)<=1_000_000:raise ValueError("expected 1–1,000,000 bytes")
    r=csv.DictReader(io.StringIO(raw.decode("utf-8-sig"),newline=""),strict=True)
    if r.fieldnames!=["x","y"]:raise ValueError("expected x,y CSV header")
    a=[]
    for x in r:
        if None in x or any(v is None for v in x.values()):raise ValueError("malformed CSV row")
        a.append((num(x["x"]),num(x["y"])))
        if len(a)>5000:raise ValueError("too many calibration rows")
    return a,hashlib.sha256(raw).hexdigest()

def fit(path,degree=2,predictions=()):
    if not 1<=degree<=4:raise ValueError("degree must be 1–4")
    a,d=read(path);n=len(a);size=degree+1
    if n<=size:raise ValueError("need positive residual degrees of freedom")
    lo=min(x for x,y in a);hi=max(x for x,y in a)
    powers=[sum(x**i for x,y in a) for i in range(2*degree+1)]
    rhs=[sum(y*x**i for x,y in a) for i in range(size)]
    beta,invdiag=solve([[powers[i+j] for j in range(size)] for i in range(size)],rhs)
    mean=sum(y for x,y in a)/n
    residual=[y-predict(x,beta) for x,y in a]
    sse=sum(e**2 for e in residual)
    ss=sum((y-mean)**2 for x,y in a)
    mse=sse/(n-size)
    out=[]
    if len(predictions)>250:raise ValueError("too many predictions")
    for x in predictions:
        out.append({"x":fmt(x),"status":"interpolated" if lo<=x<=hi else "outside-calibration-range",
                    "estimated_y":fmt(predict(x,beta)) if lo<=x<=hi else None})
    return {"schema":"calcurve/1","input_sha256":d,"degree":degree,"observations":n,"x_range":[fmt(lo),fmt(hi)],
        "coefficient_order":"ascending powers in original x units","coefficients":[fmt(v) for v in beta],
        "coefficient_exact_fractions":[str(v) for v in beta],
        "coefficient_standard_errors":[fmt(mse*v,True) for v in invdiag],
        "residual_degrees_of_freedom":n-size,"residual_standard_deviation":fmt(mse,True),
        "sum_squared_residuals":fmt(sse),"max_absolute_residual":fmt(max(map(abs,residual))),
        "r_squared":fmt(1-sse/ss) if ss else None,"predictions":out}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input");p.add_argument("--degree",type=int,default=2)
    p.add_argument("--predict",action="append",default=[])
    p.add_argument("--require-interpolation",action="store_true")
    a=p.parse_args()
    try:r=fit(a.input,a.degree,[num(x) for x in a.predict])
    except (ValueError,OSError,csv.Error) as e:p.error(str(e))
    print(json.dumps(r,sort_keys=True,indent=2))
    return int(a.require_interpolation and any(x["estimated_y"] is None for x in r["predictions"]))

if __name__=="__main__":raise SystemExit(main())
