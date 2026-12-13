#!/usr/bin/env python3
"""Screen surface-to-dew-point margins using declared instrument tolerances."""
# SPDX-License-Identifier: MIT
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
import argparse
import csv
import io
import json
import math
from pathlib import Path
import sys

A,B=17.62,243.12
COLUMNS=("id","air_temperature","relative_humidity_pct","surface_temperature")


def dew_c(temp,rh):
    if not (-45<=temp<=60 and 0<rh<=100):
        raise ValueError("air must be -45–60 °C and relative humidity positive and at most 100%")
    if rh==100:
        return temp
    gain=A*temp/(B+temp)+math.log(rh/100)
    dew=B*gain/(A-gain)
    if not -45<=dew<=60:
        raise ValueError("inferred dew point outside the -45–60 °C water-phase model")
    return dew


def reading(air,rh,surface,unit,ut,ur,us):
    if not all(math.isfinite(x) for x in (air,rh,surface,ut,ur,us)):
        raise ValueError("measurement values must be finite")
    if not (0<=ut<=30 and 0<=ur<100 and 0<=us<=30):
        raise ValueError("temperature tolerances 0–30 degrees and RH tolerance 0–100 points are allowed")
    if unit=="F":
        air=(air-32)*5/9
        surface=(surface-32)*5/9
        ut*=5/9
        us*=5/9
    if not -45<=surface-us<=surface+us<=80:
        raise ValueError("surface bounds must be between -45 and 80 °C")
    dew=dew_c(air,rh)
    low=dew_c(air-ut,rh-ur)
    high=dew_c(air+ut,min(100,rh+ur))
    m=surface-dew
    lo,hi=surface-us-high,surface+us-low
    phase="below_freezing_surface_in_range" if surface-us<0 else "above_or_at_freezing_surface"
    state="above_dew_point" if lo>0 else "below_dew_point" if hi<0 else "overlaps_dew_point"
    offset=32 if unit=="F" else 0
    factor=9/5 if unit=="F" else 1
    return {"dew_point":dew*factor+offset,"dew_point_interval":[low*factor+offset,high*factor+offset],
            "surface_minus_dew_point":m*factor,"margin_interval":[lo*factor,hi*factor],
            "relation":state,"phase_note":phase}


def read_batch(path):
    with path.open("rb") as f:
        data=f.read(1_000_001)
    if len(data)>1_000_000:
        raise ValueError("CSV exceeds 1 MB")
    r=csv.reader(io.StringIO(data.decode("utf-8-sig"),newline=""),strict=True)
    if next(r,[])!=list(COLUMNS):
        raise ValueError("CSV header must be "+",".join(COLUMNS))
    rows=[]; seen=set()
    for row in r:
        if len(rows)>=5000 or len(row)!=4:
            raise ValueError(f"line {r.line_num}: invalid row or too many records")
        name=row[0].strip()
        if not name or len(name)>120 or name in seen:
            raise ValueError(f"line {r.line_num}: invalid or duplicate observation ID")
        seen.add(name)
        rows.append((name,*map(float,row[1:])))
    if not rows:
        raise ValueError("CSV must contain a reading")
    return rows


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    sc=p.add_subparsers(dest="command",required=True)
    one=sc.add_parser("spot")
    one.add_argument("air",type=float); one.add_argument("rh",type=float); one.add_argument("surface",type=float)
    batch=sc.add_parser("batch")
    batch.add_argument("file",type=Path)
    for a in (one,batch):
        a.add_argument("--unit",required=True,choices=("C","F"))
        a.add_argument("--air-tol",type=float,default=0)
        a.add_argument("--rh-tol",type=float,default=0)
        a.add_argument("--surface-tol",type=float,default=0)
    a=p.parse_args(argv)
    try:
        rows=read_batch(a.file) if a.command=="batch" else [("spot",a.air,a.rh,a.surface)]
        out=[{"id":n,**reading(t,r,s,a.unit,a.air_tol,a.rh_tol,a.surface_tol)} for n,t,r,s in rows]
        result={"schema":1,"unit":a.unit,"readings":out,
                "counts":{k:sum(x["relation"]==k for x in out) for k in
                          ("above_dew_point","below_dew_point","overlaps_dew_point")}}
    except (OSError,ValueError,csv.Error,OverflowError) as exc:
        print("Dew-margin estimate unavailable:",exc,file=sys.stderr)
        return 2
    print(json.dumps(result,indent=2,allow_nan=False))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
