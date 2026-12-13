#!/usr/bin/env python3
"""Uniform-flow worksheet for a trapezoidal open channel in SI units."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
import argparse
from dataclasses import dataclass
import json
import math
import sys

G = 9.80665


def bounded(x, lo, hi, name):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not lo <= x <= hi:
        raise ValueError(f"{name} must be finite and in [{lo}, {hi}]")
    return x


@dataclass(frozen=True)
class Channel:
    bottom: float
    left: float
    right: float
    slope: float
    roughness: float

    def __post_init__(self):
        bounded(self.bottom,0,10000,"bottom width (m)")
        bounded(self.left,0,100,"left side slope (H:V)")
        bounded(self.right,0,100,"right side slope (H:V)")
        bounded(self.slope,1e-9,0.2,"bed slope (m/m)")
        bounded(self.roughness,0.001,1,"Manning roughness")
        if not (self.bottom or self.left or self.right):
            raise ValueError("a triangular channel needs at least one nonzero side slope")

    def section(self, y):
        bounded(y,0,1000,"depth (m)")
        m=self.left+self.right
        a=y*(self.bottom+.5*m*y)
        width=self.bottom+m*y
        perimeter=self.bottom+y*(math.hypot(1,self.left)+math.hypot(1,self.right))
        return a,width,perimeter

    def discharge(self,y):
        a,_,p=self.section(y)
        return a*(a/p)**(2/3)*math.sqrt(self.slope)/self.roughness if a else 0.0

    def critical_discharge(self,y):
        a,w,_=self.section(y)
        return a*math.sqrt(G*a/w) if a else 0.0


def invert(fn,q):
    bounded(q,1e-10,1e15,"discharge (m³/s)")
    lo=0.0; hi=1.0
    while fn(hi)<q and hi<1000:
        hi=min(1000,hi*2)
    if fn(hi)<q:
        raise ValueError("required depth exceeds the 1000 m numerical domain")
    for _ in range(100):
        mid=(lo+hi)/2
        if mid==lo or mid==hi:
            break
        if fn(mid)<q:
            lo=mid
        else:
            hi=mid
    return (lo+hi)/2


def analyze(channel, *, depth=None, flow=None, bankfull=None):
    if (depth is None)==(flow is None):
        raise ValueError("give exactly one of water depth or flow")
    y=invert(channel.discharge,flow) if depth is None else bounded(depth,0,1000,"depth (m)")
    q=channel.discharge(y)
    a,w,p=channel.section(y)
    v=q/a if a else 0.0
    fr=v/math.sqrt(G*a/w) if a else None
    out={"schema_version":1,"depth_m":y,"discharge_m3_s":q,"area_m2":a,
         "top_width_m":w,"wetted_perimeter_m":p,"hydraulic_radius_m":a/p if p else 0.0,
         "mean_velocity_m_s":v,"froude_number":fr,
         "critical_depth_m":invert(channel.critical_discharge,q) if 1e-10<=q<=channel.critical_discharge(1000) else None}
    if flow is not None:
        out["requested_discharge_m3_s"]=flow
        out["flow_residual_m3_s"]=q-flow
    if bankfull is not None:
        bounded(bankfull,0,1000,"bankfull depth (m)")
        out["bankfull_discharge_m3_s"]=channel.discharge(bankfull)
        out["bankfull_depth_m"]=bankfull
        out["distance_to_bank_lip_m"]=bankfull-y
    return out


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("bottom","slope","roughness"):
        p.add_argument("--"+k,type=float,required=True)
    for k in ("left","right"):p.add_argument("--"+k,type=float,default=0)
    p.add_argument("--bankfull",type=float)
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--depth",type=float);mode.add_argument("--flow",type=float)
    a=p.parse_args(argv)
    try:
        c=Channel(a.bottom,a.left,a.right,a.slope,a.roughness)
        r=analyze(c,depth=a.depth,flow=a.flow,bankfull=a.bankfull)
        print(json.dumps(r,indent=2,allow_nan=False));return 0
    except ValueError as e:
        print(f"channelgauge: {e}",file=sys.stderr);return 2


if __name__=="__main__":raise SystemExit(main())
