# SPDX-License-Identifier: MIT
"""AgeBasis, by Adam Joseph Rivers, Synthicsoft Labs LLC."""
import argparse
import csv
from decimal import Decimal as D, ROUND_CEILING, ROUND_FLOOR, ROUND_HALF_EVEN, localcontext
import json
from pathlib import Path
import re

FIELDS=["sample","kind","fraction_modern","sigma_fm"]
TAU=D(8033)
def scalar(s):
    if not isinstance(s,str) or not re.fullmatch(r"[0-9]{1,2}(?:\.[0-9]{1,12})?",s):
        raise ValueError("fraction fields require unsigned decimals up to 12 decimal places")
    x=D(s)
    if x>D(10):
        raise ValueError("fraction value exceeds supported upper bound 10; check units")
    return x

def age(f):
    if f<=0:
        raise ValueError("log conversion requires a strictly positive fraction")
    with localcontext() as c:
        c.prec=50
        return -TAU*f.ln()

def shown(n, rounding=ROUND_HALF_EVEN):
    if n is None:
        return None
    x=n.quantize(D("0.001"),rounding=rounding)
    return format(abs(x) if not x else x,"f")

def result(name,kind,f,s):
    row={"sample":name,"kind":kind,"fraction_modern":format(f,"f")}
    if kind=="upper_limit":
        if s is not None or not 0<f<=1:
            raise ValueError("upper_limit needs a positive fraction <=1 and blank sigma_fm")
        return dict(row,age_bp=None,age_at_reported_limit_bp=shown(age(f), ROUND_FLOOR),
                    age_relation="at_least_age_at_reported_limit")
    if kind!="estimate" or s is None or f<=0:
        raise ValueError("estimate needs a positive fraction and nonnegative sigma_fm")
    with localcontext() as c:
        c.prec=50
        y=age(f)
        lo,hi=f-s,f+s
        return dict(row,sigma_fm=format(s,"f"),age_bp=shown(y),
                    first_order_sigma_bp=shown(TAU*s/f),
                    band_young_bp=shown(age(hi), ROUND_FLOOR),band_old_bp=shown(age(lo), ROUND_CEILING) if lo>0 else None,
                    band_old_open=lo<=0,
                    above_modern_reference=f>1)

def process(reader):
    if reader.fieldnames!=FIELDS:
        raise ValueError("expected CSV header "+",".join(FIELDS))
    seen=set()
    out=[]
    for line,row in enumerate(reader,2):
        try:
            if set(row)!=set(FIELDS) or any(row[k] is None for k in FIELDS):
                raise ValueError("wrong column count")
            name=row["sample"]
            if not name or len(name)>120 or not name.isprintable() or name in seen or len(seen)>=10000:
                raise ValueError("require unique printable sample IDs up to 120 characters (maximum 10000 rows)")
            f=scalar(row["fraction_modern"])
            s=scalar(row["sigma_fm"]) if row["sigma_fm"]!="" else None
            out.append(result(name,row["kind"],f,s))
            seen.add(name)
        except ValueError as e:
            raise ValueError(f"line {line}: {e}") from e
    if not out:
        raise ValueError("input has no samples")
    return {"method":"conventional-radiocarbon-age","unit":"radiocarbon years BP (1950 reference)",
            "calibrated_calendar_dates":False,"sample_count":len(out),"rows":out}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("samples",type=Path)
    args=p.parse_args(argv)
    try:
        if args.samples.stat().st_size>2_000_000:
            raise ValueError("sample table exceeds 2 MB")
        with args.samples.open(encoding="utf-8-sig",newline="") as f:
            out=process(csv.DictReader(f,strict=True))
    except (OSError,ValueError,ArithmeticError,csv.Error) as e:
        p.exit(2,f"agebasis: {e}\n")
    print(json.dumps(out,ensure_ascii=True,indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
