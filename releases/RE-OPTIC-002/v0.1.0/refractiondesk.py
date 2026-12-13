#!/usr/bin/env python3
"""Calculate reflection and transmission at a transparent single interface."""
# SPDX-License-Identifier: MIT
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
import argparse
import csv
import json
import math
import sys


def index(n):
    if type(n) not in (float,int) or not .5<=n<=5:
        raise ValueError("refractive indices must be finite and within 0.5–5")
    return float(n)


def characteristics(a,b):
    a,b=index(a),index(b)
    return {"incident_index":a,"transmitted_index":b,
            "brewster_deg":None if a==b else math.degrees(math.atan2(b,a)),
            "critical_deg":math.degrees(math.asin(b/a)) if a>b else None}


def fractions(a,b,angle):
    dims=characteristics(a,b)
    a,b=dims["incident_index"],dims["transmitted_index"]
    if type(angle) not in (float,int) or not 0<=angle<90:
        raise ValueError("incidence angle in degrees must satisfy 0 <= angle < 90")
    ci=math.cos(math.radians(angle))
    sin_t=(a/b)*math.sin(math.radians(angle))
    critical=dims["critical_deg"]
    if a==b:
        state="index_matched"
        deg=angle
        rs=rp=0.0
        ts=tp=1.0
    elif critical is not None and angle>critical:
        state="total_internal_reflection"
        deg=None
        rs=rp=1.0
        ts=tp=0.0
    elif critical is not None and angle==critical:
        state="critical"
        deg=90.0
        rs=rp=1.0
        ts=tp=0.0
    else:
        state="transmitting"
        sin_t=min(1.0,sin_t)
        ct=math.sqrt(max(0.0,(1-sin_t)*(1+sin_t)))
        deg=math.degrees(math.asin(sin_t))
        sden=a*ci+b*ct
        pden=b*ci+a*ct
        rs=((a*ci-b*ct)/sden)**2
        rp=((b*ci-a*ct)/pden)**2
        ts=min(1.0,4*a*b*ci*ct/sden**2)
        tp=min(1.0,4*a*b*ci*ct/pden**2)
    return {"incidence_deg":angle,"refraction_deg":deg,"state":state,"reflectance_s":rs,
            "reflectance_p":rp,"transmittance_s":ts,"transmittance_p":tp,
            "reflectance_unpolarized":(rs+rp)/2,"transmittance_unpolarized":(ts+tp)/2}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="mode",required=True)
    for name in ("point","sweep","angles"):
        a=sub.add_parser(name)
        a.add_argument("n1",type=float)
        a.add_argument("n2",type=float)
        if name=="point":
            a.add_argument("angle",type=float)
        elif name=="sweep":
            a.add_argument("start",type=float);a.add_argument("stop",type=float)
            a.add_argument("step",type=float);a.add_argument("--csv",action="store_true")
    a=p.parse_args(argv)
    try:
        meta=characteristics(a.n1,a.n2)
        if a.mode=="angles":
            rows=[]
        elif a.mode=="point":
            rows=[fractions(a.n1,a.n2,a.angle)]
        else:
            if not 0<=a.start<=a.stop<90 or not 0<a.step<90:
                raise ValueError("invalid sweep limits; require 0 <= start <= stop < 90 and positive step")
            quotient=(a.stop-a.start)/a.step
            if quotient>=10000:
                raise ValueError("sweep is limited to 10,000 angles")
            count=math.floor(quotient+4*math.ulp(quotient))+1
            rows=[fractions(a.n1,a.n2,min(a.stop,a.start+i*a.step)) for i in range(count)]
    except (ValueError,OverflowError,ZeroDivisionError) as exc:
        print("Interface calculation unavailable:",exc,file=sys.stderr)
        return 2
    if a.mode=="sweep" and a.csv:
        writer=csv.DictWriter(sys.stdout,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    else:
        print(json.dumps({"schema":1,**meta,"samples":rows},indent=2,allow_nan=False))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
