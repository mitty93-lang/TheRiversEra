#!/usr/bin/env python3
"""Compare direct light layouts over a horizontal rectangular work plane."""
# SPDX-License-Identifier: MIT
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
import argparse
import csv
import json
import math
from pathlib import Path
import statistics
import sys

MAX_OPERATIONS = 2_000_000


def finite(x, name, low, high):
    if type(x) not in (float,int) or not low <= x <= high:
        raise ValueError(f"{name} must be a finite number in [{low}, {high}]")
    return float(x)


def dimensions(doc):
    plane=doc.get("plane")
    if not isinstance(plane,dict):
        raise ValueError("missing plane")
    w=finite(plane.get("width_m"),"width",.1,500)
    l=finite(plane.get("length_m"),"length",.1,500)
    nx,ny=plane.get("nx"),plane.get("ny")
    if any(type(n) is not int or not 2<=n<=300 for n in (nx,ny)):
        raise ValueError("nx and ny must be integers from 2 through 300")
    return w,l,nx,ny


def compile_fixture(f):
    if not isinstance(f,dict):
        raise ValueError("fixture must be an object")
    x=finite(f.get("x_m"),"fixture x",-1000,1000)
    y=finite(f.get("y_m"),"fixture y",-1000,1000)
    h=finite(f.get("height_m"),"fixture height above plane",.1,100)
    lumens=finite(f.get("lumens"),"downward flux",0,1_000_000)
    n=finite(f.get("beam_power"),"beam power",0,300)
    # Integrate cos(theta)^n over the lower hemisphere to normalize to flux.
    return x,y,h,lumens,n,lumens*(n+1)/(2*math.pi)


def lux_at(x,y,fixtures):
    terms=[]
    for fx,fy,h,_,n,i0 in fixtures:
        r2=(x-fx)**2+(y-fy)**2+h*h
        terms.append(i0*(h/math.sqrt(r2))**(n+1)/r2)
    return math.fsum(terms)


def evaluate(w,l,nx,ny,fixtures,threshold,keep_grid=False):
    step_x=w/nx
    step_y=l/ny
    data=[]
    points=[] if keep_grid else None
    covered=0
    for iy in range(ny):
        y=(iy+.5)*step_y
        for ix in range(nx):
            x=(ix+.5)*step_x
            lux=lux_at(x,y,fixtures)
            data.append(lux)
            covered+=lux>=threshold
            if points is not None:
                points.append((x,y,lux))
    low=min(data)
    avg=statistics.fmean(data)
    return {
        "sample_points":len(data),"minimum_lux":low,"average_lux":avg,
        "maximum_lux":max(data),"minimum_to_average":low/avg if avg else None,
        "fraction_at_or_above_target":covered/len(data),
        "estimated_flux_on_plane_lm":avg*w*l,
        "declared_downward_flux_lm":math.fsum(f[3] for f in fixtures),
    },points


def analyze(doc,refine=False,grid_layout=None):
    if not isinstance(doc,dict):
        raise ValueError("config must be a JSON object")
    w,l,nx,ny=dimensions(doc)
    target=finite(doc.get("target_lux"),"target",.01,1_000_000)
    layouts=doc.get("layouts")
    if not isinstance(layouts,list) or not 1<=len(layouts)<=16:
        raise ValueError("configure 1–16 layouts")
    parsed={}
    for layout in layouts:
        if not isinstance(layout,dict):
            raise ValueError("each layout must be an object")
        name=layout.get("id")
        raw=layout.get("fixtures")
        if not isinstance(name,str) or not name.strip() or len(name)>80 or name in parsed:
            raise ValueError("each layout requires a unique nonempty ID")
        if not isinstance(raw,list) or not 1<=len(raw)<=128:
            raise ValueError("each layout must contain 1–128 fixtures")
        parsed[name]=[compile_fixture(f) for f in raw]
    if grid_layout is not None and grid_layout not in parsed:
        raise ValueError("unknown grid layout")
    if nx*ny*sum(map(len,parsed.values()))*(5 if refine else 1)>MAX_OPERATIONS:
        raise ValueError("grid and fixture count exceed the work budget")
    output=[]
    selected=None
    for name,fixtures in parsed.items():
        base,points=evaluate(w,l,nx,ny,fixtures,target,name==grid_layout)
        row={"id":name,**base}
        if points is not None:
            selected=points
        if refine:
            finer,_=evaluate(w,l,nx*2,ny*2,fixtures,target)
            row["refinement"]={
                "samples":finer["sample_points"],
                "average_lux":finer["average_lux"],
                "average_change_lux":finer["average_lux"]-base["average_lux"],
                "target_coverage_change":finer["fraction_at_or_above_target"]-base["fraction_at_or_above_target"],
            }
        row["grid_overestimates_total_flux"]=base["estimated_flux_on_plane_lm"]>base["declared_downward_flux_lm"]*(1+1e-9)
        output.append(row)
    return {"schema":1,"target_lux":target,"plane_m2":w*l,"layouts":output},selected


def unique(items):
    d={}
    for k,v in items:
        if k in d:
            raise ValueError("duplicate JSON field")
        d[k]=v
    return d


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("config",type=Path)
    p.add_argument("--refine",action="store_true")
    p.add_argument("--grid-csv",metavar="LAYOUT_ID",help="emit a sample-by-sample CSV")
    a=p.parse_args(argv)
    try:
        with a.config.open("rb") as f:
            raw=f.read(1_000_001)
        if len(raw)>1_000_000:
            raise ValueError("configuration exceeds 1 MB")
        report,points=analyze(json.loads(raw,object_pairs_hook=unique),a.refine,a.grid_csv)
    except (OSError,ValueError,RecursionError) as exc:
        print("Lighting calculation unavailable:",exc,file=sys.stderr)
        return 2
    if points is None:
        print(json.dumps(report,indent=2,allow_nan=False))
    else:
        writer=csv.writer(sys.stdout,lineterminator="\n")
        writer.writerow(("x_m","y_m","lux"))
        writer.writerows(points)
    return 0


if __name__=="__main__":
    raise SystemExit(main())
