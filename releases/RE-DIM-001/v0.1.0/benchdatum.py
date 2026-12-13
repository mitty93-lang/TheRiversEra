# SPDX-License-Identifier: MIT
"""BenchDatum, by Adam Joseph Rivers, Synthicsoft Labs LLC."""
import argparse
import itertools
import json
from fractions import Fraction as F
from pathlib import Path
import re

SCALE=10**9
FIELDS=("length_mm","temperature_c","cte_um_per_m_c")

def number(raw):
    if not isinstance(raw,str) or not re.fullmatch(r"[+-]?\d{1,7}(?:\.\d{1,9})?",raw):
        raise ValueError("use decimal strings with 1–7 integer and up to 9 fractional digits")
    return F(raw)

def bounds(raw):
    if not isinstance(raw,list) or len(raw)!=2:
        raise ValueError("bounded scalar requires [nominal, half_range]")
    n,h=map(number,raw)
    if h<0:
        raise ValueError("half_range must be nonnegative")
    return n, (n-h,n+h)

def normalize(L,T,A,ref):
    return L/(1+A*(T-ref)/10**6)

def inspect(raw,ref):
    if not isinstance(raw,dict) or set(raw)!=set(FIELDS):
        raise ValueError("measurement must have exactly length_mm, temperature_c and cte_um_per_m_c")
    n,limits=zip(*(bounds(raw[k]) for k in FIELDS))
    (l0,l1),(t0,t1),(a0,a1)=limits
    if not (0<l0<=l1<=10000 and -100<=a0<=a1<=100 and -20<=t0<=t1<=80):
        raise ValueError("length must be in (0,10000] mm, CTE within ±100, temperature -20 through 80 °C")
    if max(abs(t0-ref),abs(t1-ref))>20:
        raise ValueError("observations and bounds must lie within 20 °C of the reference")
    corr=[normalize(*corner,ref) for corner in itertools.product(*limits)]
    return normalize(*n,ref),min(corr),max(corr)

def fixed_int(n):
    return f"{'-' if n<0 else ''}{abs(n)//SCALE}.{abs(n)%SCALE:09d}"

def rendered(n,lo,hi):
    return {"nominal":fixed_int(round(n*SCALE)),"low":fixed_int((lo*SCALE).__floor__()),
            "high":fixed_int((hi*SCALE).__ceil__())}

def audit(raw):
    if not isinstance(raw,dict) or not {"specimen","reference_c"}<=raw.keys() or raw.keys()-{"reference_c","specimen","master","comparison_tolerance_um"}:
        raise ValueError("supply reference_c and specimen, with optional master and comparison_tolerance_um")
    ref=number(raw["reference_c"])
    if not 0<=ref<=40:
        raise ValueError("reference_c must be between 0 and 40")
    s=inspect(raw["specimen"],ref)
    out={"reference_c":raw["reference_c"],"specimen_at_reference_mm":rendered(*s)}
    if "master" in raw:
        m=inspect(raw["master"],ref)
        n,lo,hi=1000*(s[0]-m[0]),1000*(s[1]-m[2]),1000*(s[2]-m[1])
        out["master_at_reference_mm"]=rendered(*m)
        out["specimen_minus_master_um"]=rendered(n,lo,hi)
        if "comparison_tolerance_um" in raw:
            k=number(raw["comparison_tolerance_um"])
            if k<0:
                raise ValueError("comparison tolerance must be nonnegative")
            out["comparison"]=("within" if -k<=lo<=hi<=k else "outside" if hi < -k or lo > k else "overlap")
    elif "comparison_tolerance_um" in raw:
        raise ValueError("comparison requires a master")
    return out

def unique(pairs):
    out={}
    for k,v in pairs:
        if k in out:
            raise ValueError(f"duplicate JSON key: {k}")
        out[k]=v
    return out

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("observations",type=Path)
    a=p.parse_args(argv)
    try:
        with a.observations.open("rb") as f:
            data=f.read(65537)
        if len(data)>65536:
            raise ValueError("input exceeds 64 KiB")
        out=audit(json.loads(data.decode("utf-8-sig"),object_pairs_hook=unique))
    except (OSError,ValueError,TypeError,RecursionError) as e:
        p.exit(2,f"benchdatum: {e}\n")
    print(json.dumps(out,indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
