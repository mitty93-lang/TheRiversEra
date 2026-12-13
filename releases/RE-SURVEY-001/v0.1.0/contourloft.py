#!/usr/bin/env python3
"""Estimate relative storage from a measured stage-area table."""
# SPDX-License-Identifier: MIT
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
import argparse
from bisect import bisect_left,bisect_right
import csv
import io
import json
import math
from pathlib import Path
import sys

UNITS={"si":("m","m^2","m^3"),"us":("ft","acre","acre-ft")}
METHODS=("conic","end-area")


def parse(text):
    r=csv.reader(io.StringIO(text,newline=""),strict=True)
    header=next(r,[])
    if header not in (["stage","area"],["stage","area","reference_volume"]):
        raise ValueError("expected stage,area and optionally reference_volume")
    stages,areas,ref=[],[],[]
    for row in r:
        if len(row)!=len(header) or len(stages)>=10000:
            raise ValueError("invalid or too many table rows")
        values=[float(x) for x in row]
        if any(not math.isfinite(x) or abs(x)>1e14 for x in values):
            raise ValueError("nonfinite or out-of-range table value")
        stage,area=values[:2]
        if area<0 or (stages and (stage<=stages[-1] or area<areas[-1])):
            raise ValueError("stages must increase and surface areas must be nonnegative and nondecreasing")
        stages.append(stage)
        areas.append(area)
        if len(values)==3:
            v=values[2]
            if v<0 or (ref and v<ref[-1]):
                raise ValueError("reference volume must be nonnegative and nondecreasing")
            ref.append(v)
    if len(stages)<2:
        raise ValueError("provide at least two stage-area rows")
    return stages,areas,ref


def slice_at(delta,a,b,t,method):
    if method=="conic":
        lo=math.sqrt(a)
        mid=lo+(math.sqrt(b)-lo)*t
        return delta*t*(lo*lo+lo*mid+mid*mid)/3,mid*mid
    mid=a+(b-a)*t
    return delta*t*(a+mid)/2,mid


class Curve:
    def __init__(self,stages,areas,method):
        self.stages,self.areas,self.method=stages,areas,method
        self.volumes=[0.0]
        for i,(lo,hi) in enumerate(zip(stages,stages[1:])):
            v,_=slice_at(hi-lo,areas[i],areas[i+1],1,method)
            next_volume=math.fsum((self.volumes[-1],v))
            if v>0 and next_volume==self.volumes[-1]:
                raise ValueError("table dynamic range exceeds storage precision")
            self.volumes.append(next_volume)

    def part(self,i,t):
        return slice_at(self.stages[i+1]-self.stages[i],self.areas[i],self.areas[i+1],t,self.method)

    def at_stage(self,stage):
        if not math.isfinite(stage) or not self.stages[0]<=stage<=self.stages[-1]:
            raise ValueError("queried stage outside measured table")
        i=bisect_right(self.stages,stage)-1
        if self.stages[i]==stage:
            return {"stage":stage,"area":self.areas[i],"volume_above_first_stage":self.volumes[i]}
        t=(stage-self.stages[i])/(self.stages[i+1]-self.stages[i])
        volume,area=self.part(i,t)
        return {"stage":stage,"area":area,"volume_above_first_stage":self.volumes[i]+volume}

    def at_volume(self,volume):
        if not math.isfinite(volume) or not 0<=volume<=self.volumes[-1]:
            raise ValueError("queried relative volume outside measured table")
        low,high=bisect_left(self.volumes,volume),bisect_right(self.volumes,volume)
        if high>low:
            return {"relative_volume":volume,"stage_low":self.stages[low],"stage_high":self.stages[high-1]}
        idx=low-1
        local=volume-self.volumes[idx]
        a,b=0.0,1.0
        for _ in range(59):
            t=(a+b)/2
            if self.part(idx,t)[0]<local:
                a=t
            else:
                b=t
        stage=self.stages[idx]+((a+b)/2)*(self.stages[idx+1]-self.stages[idx])
        return {"relative_volume":volume,"stage_low":stage,"stage_high":stage}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv",type=Path)
    p.add_argument("--units",required=True,choices=UNITS)
    p.add_argument("--method",choices=(*METHODS,"both"),default="both")
    p.add_argument("--stage",type=float,action="append",default=[])
    p.add_argument("--volume",type=float,action="append",default=[])
    a=p.parse_args(argv)
    try:
        with a.csv.open("rb") as f:
            raw=f.read(1_000_001)
        if len(raw)>1_000_000:
            raise ValueError("CSV exceeds 1 MB")
        if len(a.stage)+len(a.volume)>1000:
            raise ValueError("at most 1000 queries are supported")
        stages,areas,refs=parse(raw.decode("utf-8-sig"))
        unit_stage,unit_area,unit_vol=UNITS[a.units]
        result={"schema":1,"units":{"stage":unit_stage,"area":unit_area,"volume":unit_vol},
                "baseline_stage":stages[0],"top_stage":stages[-1],"source_rows":len(stages),"methods":{}}
        for method in METHODS if a.method=="both" else (a.method,):
            model=Curve(stages,areas,method)
            history=[{"stage":z,"area":b,"volume_above_first_stage":v}
                     for z,b,v in zip(stages,areas,model.volumes)]
            row={"nodes":history,"stage_queries":[model.at_stage(z) for z in a.stage],
                 "volume_queries":[model.at_volume(v) for v in a.volume]}
            if refs:
                for record,ref in zip(history,refs):
                    record["reference_relative_volume"]=ref-refs[0]
                    record["model_minus_reference"]=record["volume_above_first_stage"]-(ref-refs[0])
            result["methods"][method]=row
    except (OSError,ValueError,csv.Error) as exc:
        print("Storage estimate unavailable:",exc,file=sys.stderr)
        return 2
    print(json.dumps(result,indent=2,allow_nan=False))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
