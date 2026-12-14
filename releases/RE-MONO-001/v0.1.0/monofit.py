# SPDX-License-Identifier: MIT
"""MonoFit, by Adam Joseph Rivers, Synthicsoft Labs LLC."""
import argparse,csv,json,re
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
from pathlib import Path

HEADER=("point","observed","weight")

def value(s):
    if not isinstance(s,str) or not re.fullmatch(r"[+-]?[0-9]{1,9}(?:\.[0-9]{1,9})?",s):
        raise ValueError("expected decimal with up to nine digits either side of the decimal point")
    return F(s)

def parse(reader):
    if reader.fieldnames!=list(HEADER):
        raise ValueError("expected CSV header point,observed,weight")
    data=[]; seen=set()
    for line,row in enumerate(reader,2):
        if set(row)!=set(HEADER) or any(row[k] is None for k in HEADER):
            raise ValueError(f"line {line}: incorrect number of fields")
        name=row["point"]
        if not name or not name.isprintable() or len(name)>120 or name in seen or len(data)>=10000:
            raise ValueError(f"line {line}: require unique printable labels (120 characters, 10000 rows maximum)")
        y,w=map(value,(row["observed"],row["weight"]))
        if w<=0:
            raise ValueError(f"line {line}: weight must be positive")
        data.append((name,y,w))
        seen.add(name)
    if not data:
        raise ValueError("no data")
    return data

def fit(data,direction="up"):
    if direction not in ("up","down") or not data or any(w<=0 for _,_,w in data):
        raise ValueError("expected observations, positive weights and up/down direction")
    s=1 if direction=="up" else -1
    stack=[]
    for i,(_,y,w) in enumerate(data):
        stack.append((i,i+1,s*y*w,w))
        # Merge violations and equal means for maximal reproducible constant blocks.
        while len(stack)>1 and stack[-2][2]*stack[-1][3]>=stack[-1][2]*stack[-2][3]:
            b=stack.pop(); a=stack.pop()
            stack.append((a[0],b[1],a[2]+b[2],a[3]+b[3]))
    f=[]; blocks=[]
    for a,b,total,w in stack:
        z=s*total/w
        f.extend([z]*(b-a))
        blocks.append((a,b,z,w))
    return f,blocks

def certificate(data,f,direction):
    s=1 if direction=="up" else -1
    prefix=F()
    for i,(_,y,w) in enumerate(data):
        prefix+=s*w*(y-f[i])
        if prefix<0 or (i+1<len(f) and (s*f[i]>s*f[i+1] or (f[i]!=f[i+1] and prefix))):
            return False
    return prefix==0

def num(x):
    return D(x.numerator)/x.denominator

def output(data,direction):
    f,blocks=fit(data,direction)
    if not certificate(data,f,direction):
        raise ArithmeticError("exact optimality certificate failed")
    with localcontext() as c:
        c.prec=50
        sse=sum(num(w*(y-z)**2) for (_,y,w),z in zip(data,f))
        return {"direction":direction,"optimality_certificate":"exact",
                "weighted_squared_error_decimal":format(sse,".12g"),
                "blocks":[{"first_point":data[a][0],"last_point":data[b-1][0],
                           "weight_exact":str(w),"fitted_exact":str(z)} for a,b,z,w in blocks],
                "rows":[{"point":name,"observed_exact":str(y),"weight_exact":str(w),
                         "fitted_exact":str(z),"fitted_decimal":format(num(z),".12g")}
                         for (name,y,w),z in zip(data,f)]}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("observations",type=Path)
    p.add_argument("--direction",choices=["up","down"],default="up")
    a=p.parse_args(argv)
    try:
        if a.observations.stat().st_size>2_000_000:
            raise ValueError("input exceeds 2 MB")
        with a.observations.open(encoding="utf-8-sig",newline="") as f:
            out=output(parse(csv.DictReader(f,strict=True)),a.direction)
    except (OSError,ValueError,ArithmeticError,csv.Error) as e:
        p.exit(2,f"monofit: {e}\n")
    print(json.dumps(out,indent=2,ensure_ascii=True))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
