#!/usr/bin/env python3
"""Compare direct-beam window solar gain with and without a rectangular overhang.

Copyright 2026 Synthicsoft Labs LLC. Adam Joseph Rivers, CEO & Founder.
Original code is MIT licensed.
"""
import argparse
import calendar
from dataclasses import dataclass
from datetime import datetime, timezone
import json
import math
import sys


def bound(name, x, low, high):
    if isinstance(x, bool) or not isinstance(x, (float, int)) or not low <= x <= high:
        raise ValueError(f"{name} must be a finite number between {low} and {high}")
    return float(x)


def read_instant(value):
    try:
        t = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if t.utcoffset() is None:
            raise ValueError
        return t
    except (ValueError, OverflowError):
        raise ValueError("timestamp must be ISO 8601 with a UTC offset, e.g. 2026-06-21T12:00:00-06:00") from None


def sun(instant, lat, lon):
    """NOAA fractional-year approximation; returns geometric (no refraction) angles."""
    lat = math.radians(bound("latitude", lat, -89.99, 89.99))
    lon = bound("east-positive longitude", lon, -180, 180)
    if instant.utcoffset() is None:
        raise ValueError("timestamp requires UTC offset")
    t = instant.astimezone(timezone.utc)
    if not 1901 <= t.year <= 2099:
        raise ValueError("timestamp must fall in 1901–2099 UTC")
    ht = t.hour + t.minute/60 + (t.second + t.microsecond/1e6)/3600
    g = math.tau/(365 + calendar.isleap(t.year))*(t.timetuple().tm_yday - 1 + (ht-12)/24)
    eq = 229.18*(.000075+.001868*math.cos(g)-.032077*math.sin(g)
                 -.014615*math.cos(2*g)-.040849*math.sin(2*g))
    decl = (.006918-.399912*math.cos(g)+.070257*math.sin(g)-.006758*math.cos(2*g)
            +.000907*math.sin(2*g)-.002697*math.cos(3*g)+.00148*math.sin(3*g))
    hour = math.radians(((60*ht+eq+4*lon)%1440)/4-180)
    east = -math.cos(decl)*math.sin(hour)
    north = math.cos(lat)*math.sin(decl)-math.sin(lat)*math.cos(decl)*math.cos(hour)
    up = math.sin(lat)*math.sin(decl)+math.cos(lat)*math.cos(decl)*math.cos(hour)
    horiz = math.hypot(east,north)
    return math.degrees(math.atan2(up,horiz)), (
        None if horiz < 1e-12 else math.degrees(math.atan2(east,north))%360
    )


@dataclass(frozen=True)
class Window:
    azimuth: float
    width: float
    height: float
    depth: float
    gap: float
    side_margin: float
    shgc: float

    def validate(self):
        bound("facade azimuth",self.azimuth,0,360)
        bound("width",self.width,.001,100)
        bound("height",self.height,.001,100)
        for name in ("depth","gap","side_margin"):
            bound(name,getattr(self,name),0,100)
        bound("solar heat gain coefficient",self.shgc,0,1)


def window_gain(w, elevation, solar_azimuth, dni):
    w.validate()
    elev = math.radians(bound("solar elevation",elevation,-90,90))
    dni = bound("DNI",dni,0,1500)
    if solar_azimuth is None:
        if abs(elevation) != 90:
            raise ValueError("undefined azimuth requires exactly vertical sun")
        rel = 0
    else:
        rel = math.radians(bound("solar azimuth",solar_azimuth,0,360)-w.azimuth)
    front = max(0,math.cos(elev)*math.cos(rel))
    above = elevation > 0
    face = above and front > 1e-12
    shaded = 0.0
    if face and w.depth > 0:
        # Integrate horizontal overlap of the projected overhang over window height.
        up = math.sin(elev)
        shear = abs(math.cos(elev)*math.sin(rel))/up
        a,b = w.gap,min(w.height+w.gap,w.depth*up/front)
        if b > a:
            split = [a,b]
            if shear:
                split.extend(v for v in (w.side_margin/shear,(w.side_margin+w.width)/shear) if a < v < b)
            split.sort()
            def overlap(y):
                return min(w.width,max(0,w.width+w.side_margin-shear*y))
            shaded = math.fsum((y-x)*(overlap(x)+overlap(y))*.5 for x,y in zip(split,split[1:]))
    area = w.width*w.height
    fraction = min(1, max(0, shaded/area))
    bare = dni*front*area*w.shgc if face else 0
    return dict(sun_hits_facade=face, facade_incidence_cosine=front if face else 0,
                shaded_fraction=fraction,
                bare_direct_heat_gain_w=bare, direct_heat_gain_w=bare*(1-fraction),
                blocked_direct_heat_gain_w=bare*fraction)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    for k in ("lat","lon","facade","width","height","depth","dni"):
        p.add_argument("--"+k,type=float,required=True)
    p.add_argument("--time", required=True)
    for k,v in (("gap",0),("side-margin",0),("shgc",.55)):
        p.add_argument("--"+k,type=float,default=v)
    a = p.parse_args(argv)
    try:
        instant = read_instant(a.time)
        elevation, azimuth = sun(instant,a.lat,a.lon)
        w = Window(a.facade,a.width,a.height,a.depth,a.gap,a.side_margin,a.shgc)
        result = window_gain(w,elevation,azimuth,a.dni)
        print(json.dumps(dict(schema_version=1, time_utc=instant.astimezone(timezone.utc).isoformat(),
             solar_elevation_deg=elevation, solar_azimuth_deg=azimuth,
             dni_w_m2=a.dni, **result),allow_nan=False,indent=2))
        return 0
    except (ValueError,OverflowError) as e:
        print(f"shade-yield: {e}",file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
