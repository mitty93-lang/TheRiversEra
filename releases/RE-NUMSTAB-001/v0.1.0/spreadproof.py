import argparse,hashlib,json,math,re,sys
from pathlib import Path
from fractions import Fraction
from decimal import Decimal,localcontext
def load(raw):
    lines=raw.decode('ascii').splitlines()
    markers=[i for i,l in enumerate(lines) if l.strip()=='Data: Y']
    if len(markers)>1:raise ValueError('ambiguous data section')
    if markers:lines=lines[markers[0]+2:]
    out=[]
    for l in lines:
        t=l.strip()
        if not t:continue
        if not re.fullmatch(r'[+-]?(?:[0-9]{1,25}(?:\.[0-9]{0,25})?|\.[0-9]{1,25})',t):
            raise ValueError('invalid numeric row')
        out.append(Fraction(t))
    if not 2<=len(out)<=100000:raise ValueError('expected 2–100000 values')
    return out
def audit(raw):
    x=load(raw);n=len(x);a=sum(x)/n;d=[t-a for t in x]
    moments=sum(t*t for t in d);v=moments/(n-1)
    r=None if not moments else sum(x*y for x,y in zip(d,d[1:]))/moments
    f=list(map(float,x));naive=(sum(x*x for x in f)-sum(f)**2/n)/(n-1)
    def dec(q):return Decimal(q.numerator)/Decimal(q.denominator)
    with localcontext() as ctx:
        ctx.prec=40
        return dict(input_sha256=hashlib.sha256(raw).hexdigest(),count=n,mean=str(dec(a)),sample_variance=str(dec(v)),
           sample_stddev=str(dec(v).sqrt()),lag1_autocorrelation=None if r is None else str(dec(r)),
           naive_float_stddev=None if naive<0 else math.sqrt(naive),naive_float_negative_variance=naive<0)
def main():
    p=argparse.ArgumentParser();p.add_argument('sample',type=Path);a=p.parse_args()
    try:print(json.dumps(audit(a.sample.read_bytes()),indent=2,allow_nan=False))
    except (ValueError,ArithmeticError,OSError) as e:print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':raise SystemExit(main())
