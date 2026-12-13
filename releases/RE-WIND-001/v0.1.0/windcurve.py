#!/usr/bin/env python3
"""Combine a declared wind-speed distribution or duration table with a turbine power curve."""
# SPDX-License-Identifier: MIT
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
import argparse
from bisect import bisect_right
import json
import math
from pathlib import Path
import sys


def bounded(value, label, lower, upper):
    if type(value) not in (int,float) or not lower<=value<=upper:
        raise ValueError(f"{label} must be a finite number in [{lower}, {upper}]")
    return float(value)


class Curve:
    def __init__(self,points):
        if not isinstance(points,list) or not 2<=len(points)<=64:
            raise ValueError("use 2–64 power curve points")
        self.speed=[]
        self.power=[]
        for point in points:
            if not isinstance(point,list) or len(point)!=2:
                raise ValueError("each curve point requires speed and power")
            v=bounded(point[0],"curve speed in m/s",0,150)
            p=bounded(point[1],"curve power in kW",0,100_000)
            if self.speed and v<=self.speed[-1]:
                raise ValueError("curve speeds must strictly increase")
            self.speed.append(v); self.power.append(p)
        self.rated=max(self.power)
        if self.rated<=0:
            raise ValueError("at least one curve point must supply positive power")

    def at(self,v):
        if v<self.speed[0] or v>=self.speed[-1]:
            return 0.0
        i=bisect_right(self.speed,v)-1
        span=self.speed[i+1]-self.speed[i]
        t=(v-self.speed[i])/span
        return self.power[i]+(self.power[i+1]-self.power[i])*t

    def expectations(self,shape,scale,parts):
        def survival(v):
            return math.exp(-(v/scale)**shape)
        terms=[]
        for i,(lo,hi) in enumerate(zip(self.speed,self.speed[1:])):
            h=(hi-lo)/parts
            prev=survival(lo)
            for k in range(parts):
                right=hi if k+1==parts else lo+(k+1)*h
                r=survival(right)
                # Evaluate inside the current segment, not at cut-out.
                t=(k+.5)/parts
                p=self.power[i]+(self.power[i+1]-self.power[i])*t
                terms.append(p*(prev-r))
                prev=r
        return math.fsum(terms),1-survival(self.speed[0]),survival(self.speed[-1])


def analyze(doc):
    if not isinstance(doc,dict):
        raise ValueError("configuration must be a JSON object")
    curve=Curve(doc.get("power_curve"))
    hours=bounded(doc.get("period_hours"),"period hours",.001,8784)
    available=bounded(doc.get("availability",1),"availability",0,1)
    other_loss=bounded(doc.get("other_loss",0),"other loss",0,1)
    resource=doc.get("resource")
    if not isinstance(resource,dict):
        raise ValueError("missing resource definition")
    mode=resource.get("mode")
    refined=None
    if mode=="weibull":
        shape=bounded(resource.get("shape"),"Weibull shape",.25,10)
        scale=bounded(resource.get("scale_m_s"),"Weibull scale in m/s",.25,100)
        parts=resource.get("parts_per_segment",128)
        if type(parts) is not int or not 8<=parts<=512:
            raise ValueError("parts_per_segment must be an integer from 8 to 512")
        avg,low,high=curve.expectations(shape,scale,parts)
        fine,_,_=curve.expectations(shape,scale,2*parts)
        refined={"coarse_gross_kwh":avg*hours,"fine_gross_kwh":fine*hours,
                 "difference_kwh":(fine-avg)*hours,"recomputed_parts_per_segment":2*parts}
        avg=fine
        represented=hours
    elif mode=="duration":
        rows=resource.get("speed_hours")
        if not isinstance(rows,list) or not 1<=len(rows)<=10_000:
            raise ValueError("provide 1–10,000 speed-hours rows")
        terms=[]; all_hours=[]; lower=[]; upper=[]
        for row in rows:
            if not isinstance(row,list) or len(row)!=2:
                raise ValueError("duration rows require wind speed and hours")
            speed=bounded(row[0],"resource speed in m/s",0,150)
            n=bounded(row[1],"hours",0,8784)
            all_hours.append(n)
            terms.append(curve.at(speed)*n)
            if speed<curve.speed[0]:lower.append(n)
            if speed>=curve.speed[-1]:upper.append(n)
        represented=math.fsum(all_hours)
        if not 0<represented<=hours:
            raise ValueError("duration sample coverage must be positive and no greater than the period")
        avg=math.fsum(terms)/represented
        low,high=math.fsum(lower)/represented,math.fsum(upper)/represented
    else:
        raise ValueError("resource mode must be weibull or duration")
    gross=avg*represented
    return {"schema":1,"mode":mode,"period_hours":hours,"represented_hours":represented,
            "missing_hours":hours-represented,"rated_kw":curve.rated,
            "gross_kwh":gross,"net_kwh":gross*available*(1-other_loss),
            "measured_or_modelled_capacity_factor":avg/curve.rated,
            "fraction_of_covered_hours_below_cut_in":low,
            "fraction_of_covered_hours_at_or_above_cut_out":high,
            "refinement":refined}


def unique(items):
    out={}
    for name,value in items:
        if name in out:
            raise ValueError("duplicate JSON field")
        out[name]=value
    return out


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",type=Path)
    a=p.parse_args(argv)
    try:
        with a.input.open("rb") as f:
            raw=f.read(1_000_001)
        if len(raw)>1_000_000:
            raise ValueError("input exceeds 1 MB")
        report=analyze(json.loads(raw,object_pairs_hook=unique))
    except (OSError,ValueError,RecursionError,OverflowError) as exc:
        print("Wind energy estimate unavailable:",exc,file=sys.stderr)
        return 2
    print(json.dumps(report,indent=2,allow_nan=False))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
