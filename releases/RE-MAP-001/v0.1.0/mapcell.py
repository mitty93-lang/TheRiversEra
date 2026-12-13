#!/usr/bin/env python3
"""Calculate WebMercatorQuad tile indices without fetching tiles."""
# SPDX-License-Identifier: MIT
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
import argparse
import csv
import json
import math
import sys

LAT_LIMIT=math.degrees(math.atan(math.sinh(math.pi)))


def zoom(z):
    if type(z) is not int or not 0<=z<=24:
        raise ValueError("zoom must be a whole number from 0 to 24")
    return 1<<z


def valid(v,lo,hi,label):
    if type(v) not in (float,int) or not lo<=v<=hi:
        raise ValueError(f"{label} must be finite and inside [{lo}, {hi}]")
    return v


def x_coord(lon,n):
    return (lon+180)*n/360


def y_coord(lat,n):
    return (1-math.asinh(math.tan(math.radians(lat)))/math.pi)*n/2


def near_grid(v,n):
    # Round only tiny transform noise around exact grid boundaries.
    a=round(v)
    return float(a) if abs(v-a)<=4*math.ulp(float(n)) else v


def position(lon,lat,z):
    n=zoom(z)
    valid(lon,-180,180,"longitude"); valid(lat,-LAT_LIMIT,LAT_LIMIT,"latitude")
    # +180 and -180 refer to the same meridian for individual points.
    x=math.floor(near_grid(x_coord(lon if lon!=180 else -180,n),n))
    y=math.floor(near_grid(y_coord(lat,n),n))
    return {"zoom":z,"x":min(n-1,max(0,x)),"y":min(n-1,max(0,y))}


def extent(x,y,z):
    n=zoom(z)
    if type(x) is not int or type(y) is not int or not(0<=x<n and 0<=y<n):
        raise ValueError("tile x and y must be within the selected grid")
    def longitude(i):
        return i*360/n-180
    def latitude(i):
        return math.degrees(math.atan(math.sinh(math.pi*(1-2*i/n))))
    return {"zoom":z,"x":x,"y":y,"west":longitude(x),"east":longitude(x+1),
            "south":latitude(y+1),"north":latitude(y)}


def range_axis(start,end,n):
    a=near_grid(start,n); b=near_grid(end,n)
    if a>=b:
        # Keep genuine positive ranges narrower than projection rounding tolerance.
        a,b=start,end
    lo=max(0,min(n-1,math.floor(a)))
    hi=max(0,min(n-1,math.ceil(b)-1))
    if hi<lo:
        hi=lo
    return lo,hi


def cover(w,s,e,north,z):
    n=zoom(z)
    valid(w,-180,180,"west"); valid(e,-180,180,"east")
    valid(s,-LAT_LIMIT,LAT_LIMIT,"south"); valid(north,-LAT_LIMIT,LAT_LIMIT,"north")
    if north<=s or w==e or (w==180 and e==-180):
        raise ValueError("bounding box must have positive width and height")
    pieces=[(w,e)] if w<e else [(w,180),(-180,e)]
    x_ranges=sorted(range_axis(x_coord(a,n),x_coord(b,n),n) for a,b in pieces if a<b)
    merged=[]
    for lo,hi in x_ranges:
        if merged and lo<=merged[-1][1]+1:
            merged[-1]=(merged[-1][0],max(hi,merged[-1][1]))
        else:
            merged.append((lo,hi))
    y0,y1=range_axis(y_coord(north,n),y_coord(s,n),n)
    return {"zoom":z,"matrix":"WebMercatorQuad","crosses_antimeridian":w>e,
            "tile_count":sum(hi-lo+1 for lo,hi in merged)*(y1-y0+1),
            "ranges":[{"x_min":lo,"x_max":hi,"y_min":y0,"y_max":y1} for lo,hi in merged]}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="kind",required=True)
    a=sub.add_parser("point"); a.add_argument("lon",type=float);a.add_argument("lat",type=float);a.add_argument("zoom",type=int)
    a=sub.add_parser("bounds"); a.add_argument("x",type=int);a.add_argument("y",type=int);a.add_argument("zoom",type=int)
    a=sub.add_parser("cover")
    for name in ("west","south","east","north"):a.add_argument(name,type=float)
    a.add_argument("zoom",type=int);a.add_argument("--csv",action="store_true")
    a.add_argument("--max-tiles",type=int,default=100000)
    args=p.parse_args(argv)
    try:
        if args.kind=="point":
            result=position(args.lon,args.lat,args.zoom)
        elif args.kind=="bounds":
            result=extent(args.x,args.y,args.zoom)
        else:
            result=cover(args.west,args.south,args.east,args.north,args.zoom)
            if args.csv and (not 1<=args.max_tiles<=1_000_000 or result["tile_count"]>args.max_tiles):
                raise ValueError("CSV tile limit exceeded; use the compact coverage summary")
    except ValueError as exc:
        print("Tile calculation unavailable:",exc,file=sys.stderr)
        return 2
    if args.kind=="cover" and args.csv:
        out=csv.writer(sys.stdout,lineterminator="\n")
        out.writerow(("z","x","y"))
        for r in result["ranges"]:
            for y in range(r["y_min"],r["y_max"]+1):
                for x in range(r["x_min"],r["x_max"]+1):
                    out.writerow((result["zoom"],x,y))
    else:
        print(json.dumps(result,indent=2,allow_nan=False))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
