# SPDX-License-Identifier: MIT
"""ChromaMatch, by Adam Joseph Rivers, Synthicsoft Labs LLC."""
import argparse
import csv
import json
from math import atan2,cos,degrees,dist,exp,hypot,isfinite,radians,sin,sqrt
from pathlib import Path

HEADER=["pair","reference_condition","sample_condition","L_ref","a_ref","b_ref","L_sample","a_sample","b_sample"]
def valid(lab):
    if not (len(lab)==3 and all(isfinite(x) for x in lab) and 0<=lab[0]<=100 and all(abs(x)<=200 for x in lab[1:])):
        raise ValueError("expected finite L* in [0,100] and a*/b* in [-200,200]")
    return lab

def hue(a,b):
    return degrees(atan2(b,a))%360 if (a or b) else 0.

def c7ratio(c):
    return c**7/(c**7+25.**7)

def difference(a,b):
    l1,a1,b1=valid(a)
    l2,a2,b2=valid(b)
    g=.5*(1-sqrt(c7ratio((hypot(a1,b1)+hypot(a2,b2))/2)))
    a1*=1+g
    a2*=1+g
    c1,c2=hypot(a1,b1),hypot(a2,b2)
    h1,h2=hue(a1,b1),hue(a2,b2)
    ld,cd=l2-l1,c2-c1
    dh=h2-h1
    if c1*c2==0:
        dh=0.
        hbar=h1+h2
    else:
        if abs(abs(dh)-180)<1e-12:
            dh=180. if dh>0 else -180.
        hbar=(h1+h2)/2
        if abs(dh)>180:
            dh+=360 if dh<0 else -360
            hbar+=180 if h1+h2<360 else -180
    hd=2*sqrt(c1*c2)*sin(radians(dh/2))
    lbar,cbar=(l1+l2)/2,(c1+c2)/2
    t=1-.17*cos(radians(hbar-30))+.24*cos(radians(2*hbar))+.32*cos(radians(3*hbar+6))-.20*cos(radians(4*hbar-63))
    sl=1+.015*(lbar-50)**2/sqrt(20+(lbar-50)**2)
    sc=1+.045*cbar
    sh=1+.015*cbar*t
    rt=-2*sqrt(c7ratio(cbar))*sin(radians(60*exp(-((hbar-275)/25)**2)))
    x,y,z=ld/sl,cd/sc,hd/sh
    return sqrt(max(0.,x*x+y*y+z*z+rt*y*z))

def report(reader,limit):
    if reader.fieldnames!=HEADER:
        raise ValueError("expected CSV header "+",".join(HEADER))
    if limit is not None and not (isfinite(limit) and 0<=limit<=200):
        raise ValueError("limit must be finite and between 0 and 200")
    rows=[]
    seen=set()
    for line,row in enumerate(reader,2):
        try:
            if set(row)!=set(HEADER) or any(row[k] is None for k in HEADER):
                raise ValueError("incorrect column count")
            key=row["pair"]
            cond=row["reference_condition"]
            if not key or len(key)>120 or not key.isprintable() or key in seen or len(seen)>=10000:
                raise ValueError("require unique printable pair IDs (120 chars, 10000 rows maximum)")
            if not cond or len(cond)>120 or not cond.isprintable() or cond!=row["sample_condition"]:
                raise ValueError("reference and sample conditions must be declared and identical")
            a,b=[tuple(float(row[k]) for k in names) for names in (HEADER[3:6],HEADER[6:])]
            value=difference(a,b)
            rec={"pair":key,"condition":cond,"delta_E_00":format(value,".8f"),"delta_E_76":format(dist(a,b),".8f")}
            if limit is not None:
                rec["within_declared_delta_E_00_limit"]=value<=limit
            rows.append(rec)
            seen.add(key)
        except ValueError as e:
            raise ValueError(f"line {line}: {e}") from e
    if not rows:
        raise ValueError("no pairs supplied")
    # Preserve original row sequence on equal values and do not infer a tolerance.
    return {"method":"CIEDE2000","parametric_factors":[1,1,1],"declared_limit":limit,"pairs":rows}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("pairs",type=Path)
    p.add_argument("--limit",type=float)
    a=p.parse_args(argv)
    try:
        if a.pairs.stat().st_size>2_000_000:
            raise ValueError("input exceeds 2 MB")
        with a.pairs.open(encoding="utf-8-sig",newline="") as f:
            out=report(csv.DictReader(f,strict=True),a.limit)
    except (OSError,ValueError,ArithmeticError,csv.Error) as e:
        p.exit(2,f"chromamatch: {e}\n")
    print(json.dumps(out,indent=2))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
