"""Show exact terminating or repeating fractional digits in a chosen base."""
import argparse,json,re,sys
from fractions import Fraction
from pathlib import Path

DIGITS="0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
RAT=re.compile(r"[-+]?(?:0|[1-9][0-9]{0,40})(?:/[1-9][0-9]{0,40})?")
def integer_text(n,b):
    if n==0:return "0"
    a=[]
    while n:
        n,r=divmod(n,b);a.append(DIGITS[r])
    return "".join(reversed(a))
def expand(spec):
    if type(spec) is not dict or set(spec)!={"fraction","base","max_digits"}:
        raise ValueError("expected fraction, base and max_digits")
    x,b,m=spec["fraction"],spec["base"],spec["max_digits"]
    if type(x) is not str or not RAT.fullmatch(x) or type(b) is not int or not 2<=b<=36 or type(m) is not int or not 0<=m<=4096:
        raise ValueError("bad fraction, base or expansion limit")
    val=Fraction(x); num,den=abs(val.numerator),val.denominator
    n,r=divmod(num,den)
    seen,d={},[]
    while r and r not in seen and len(d)<m:
        seen[r]=len(d)
        q,r=divmod(r*b,den)
        d.append(DIGITS[q])
    status="terminating" if r==0 else "repeating" if r in seen else "truncated"
    split=seen[r] if status=="repeating" else len(d)
    return {"fraction":str(val),"base":b,"sign":"-" if val<0 else "+","integer":integer_text(n,b),"status":status,"prefix":"".join(d[:split]),"repeat":"".join(d[split:]),"digits_generated":len(d),"tail_remainder":r,"tail_denominator":den}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("example",type=Path);a=p.parse_args()
    try:
        with a.example.open("rb") as f: b=f.read(4097)
        if len(b)>4096:raise ValueError("input exceeds 4 KiB")
        print(json.dumps(expand(json.loads(b)),indent=2));return 0
    except (OSError,ValueError,RecursionError) as e:
        print(str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
