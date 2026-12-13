# SPDX-License-Identifier: MIT
"""TemperLab, by Adam Joseph Rivers, Synthicsoft Labs LLC."""
import argparse
import csv
from decimal import Decimal as D, localcontext, ROUND_HALF_EVEN
from fractions import Fraction
import json
from pathlib import Path
import re

def parsed(reader):
    if reader.fieldnames!=["label","numerator","denominator"]:
        raise ValueError("CSV header must be label,numerator,denominator")
    rows={}
    for row in reader:
        if set(row)!=set(reader.fieldnames):
            raise ValueError("wrong number of CSV columns")
        tag=row["label"]
        if not tag or len(tag)>80 or not tag.isprintable() or tag in rows or len(rows)>=200:
            raise ValueError("labels must be unique, printable, <=80 characters; 200 rows maximum")
        vals=[row["numerator"],row["denominator"]]
        if any(not v or not re.fullmatch(r"[0-9]{1,7}",v) or int(v)<1 for v in vals):
            raise ValueError("ratio terms must be integers from 1 through 9999999")
        f=Fraction(*map(int,vals))
        if not Fraction(1,8)<=f<=8:
            raise ValueError("supported ratios range from 1/8 through 8/1")
        rows[tag]=f
    if not rows:
        raise ValueError("no interval data")
    return rows

def fmt(x):
    v=x.quantize(D("0.000000001"),rounding=ROUND_HALF_EVEN)
    return format(abs(v) if not v else v,"f")

def compare(rows, divisions, root):
    if not 1<=len(divisions)<=64 or len(set(divisions))!=len(divisions) or any(type(n) is not int or not 1<=n<=256 for n in divisions):
        raise ValueError("provide 1–64 distinct integer octave divisions between 1 and 256")
    if not root.is_finite() or not D(1)<=root<=D(10000):
        raise ValueError("root must be 1 through 10000 Hz")
    with localcontext() as c:
        c.prec=55
        log2=D(2).ln()
        items=[]
        for div in divisions:
            steps=[]
            for tag,f in rows.items():
                ratio=D(f.numerator)/f.denominator
                octs=ratio.ln()/log2
                # Exact powers of 2 include every rational ratio that can equal a half step.
                power=f.numerator.bit_length()-f.denominator.bit_length()
                if Fraction(2)**power==f:
                    octs=D(power)
                degree=int((octs*div).to_integral_value(rounding=ROUND_HALF_EVEN))
                approx=D(degree)/div
                error=1200*(approx-octs)
                # Explicitly keep analytic zeroes like exact octaves exact.
                if abs(error)<D("1e-51"):
                    error=D(0)
                steps.append((error,{"label":tag,"target_ratio":f"{f.numerator}/{f.denominator}",
                                    "step":degree,"target_hz":fmt(root*ratio),
                                    "tempered_hz":fmt(root*(log2*approx).exp()),
                                    "signed_error_cents":fmt(error)}))
            e=[abs(k[0]) for k in steps]
            rms=(sum(x*x for x in e)/len(e)).sqrt()
            items.append((max(e),rms,div,{"divisions":div,"worst_abs_error_cents":fmt(max(e)),
                         "rms_error_cents":fmt(rms),"intervals":[k[1] for k in steps]}))
        return {"root_hz":fmt(root),"ranking":"minimum worst absolute cents error, then RMS, then fewer divisions",
                "systems":[x[3] for x in sorted(items,key=lambda x: x[:3])]}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("ratios",type=Path)
    p.add_argument("--root-hz",default="440")
    p.add_argument("--divisions",nargs="+",type=int,default=[12,19,31])
    a=p.parse_args(argv)
    try:
        if not re.fullmatch(r"[0-9]{1,5}(?:\.[0-9]{1,9})?",a.root_hz):
            raise ValueError("root is a decimal Hertz value")
        if a.ratios.stat().st_size>65536:
            raise ValueError("interval table exceeds 64 KiB")
        with a.ratios.open(encoding="utf-8-sig",newline="") as f:
            out=compare(parsed(csv.DictReader(f,strict=True)),a.divisions,D(a.root_hz))
    except (OSError,ValueError,ArithmeticError,csv.Error) as e:
        p.exit(2,f"temperlab: {e}\n")
    print(json.dumps(out,ensure_ascii=True,indent=2))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
