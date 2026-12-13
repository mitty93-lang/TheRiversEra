# SPDX-License-Identifier: MIT
"""MineralBand, by Adam Joseph Rivers, Synthicsoft Labs LLC."""
import argparse
import csv
from decimal import Decimal as D
import json
import re
from pathlib import Path

HEADER=("sample","calcium_mg_L","magnesium_mg_L","alkalinity_as_CaCO3_mg_L")
LABELS=("soft","moderately hard","hard","very hard")
ZERO=D(0)

def observation(s):
    if not isinstance(s,str) or not re.fullmatch(r"<?[0-9]{1,6}(?:\.[0-9]{1,6})?",s):
        raise ValueError("expected an unsigned decimal or < followed by a positive reporting limit")
    if s.startswith("<"):
        upper=D(s[1:])
        if not upper:
            raise ValueError("reporting limit must be positive")
        return ZERO,upper,True
    n=D(s)
    return n,n,False

def bounds(lo,hi,open_hi=False):
    return {"minimum":format(lo,"f"),"maximum":format(hi,"f"),"maximum_excluded":open_hi}

def band(x):
    return sum(x>v for v in (60,120,180))

def calculate(name,ca,mg,alk=""):
    c0,c1,cx=observation(ca)
    m0,m1,mx=observation(mg)
    lo,hi=[c*D("2.497")+m*D("4.118") for c,m in ((c0,m0),(c1,m1))]
    o=cx or mx
    row={"sample":name,"hardness":bounds(lo,hi,o),"possible_classes":LABELS[band(lo):band(hi)+1]}
    if alk:
        a,_,ax=observation(alk)
        if ax:
            raise ValueError("leave alkalinity blank unless quantified")
        row["carbonate_hardness"]=bounds(min(lo,a),min(hi,a),o and hi<=a)
        row["noncarbonate_hardness"]=bounds(max(ZERO,lo-a),max(ZERO,hi-a),o and hi>a)
    return row

def tabulate(reader):
    if reader.fieldnames!=list(HEADER):
        raise ValueError("expected CSV header "+",".join(HEADER))
    result=[]
    ids=set()
    for line,row in enumerate(reader,2):
        try:
            if set(row)!=set(HEADER) or any(row[k] is None for k in HEADER):
                raise ValueError("wrong column count")
            n=row["sample"]
            if not n or not n.isprintable() or len(n)>120 or n in ids or len(ids)>=10000:
                raise ValueError("require unique printable sample IDs (120 characters, 10000 rows maximum)")
            ids.add(n)
            result.append(calculate(n,*(row[k] for k in HEADER[1:])))
        except ValueError as e:
            raise ValueError(f"line {line}: {e}") from e
    if not result:
        raise ValueError("no observations")
    return {"unit":"mg/L as CaCO3","high_class_cutoffs_inclusive":[60,120,180],"samples":result}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("samples",type=Path)
    a=p.parse_args(argv)
    try:
        if a.samples.stat().st_size>2_000_000:
            raise ValueError("file exceeds 2 MB")
        with a.samples.open(encoding="utf-8-sig",newline="") as f:
            out=tabulate(csv.DictReader(f,strict=True))
    except (OSError,ValueError,ArithmeticError,csv.Error) as e:
        p.exit(2,f"mineralband: {e}\n")
    print(json.dumps(out,indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
