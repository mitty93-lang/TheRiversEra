"""SunLedger: circular Earth-orbit fleet solar-power simulator.
Copyright (c) 2026 Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
SPDX-License-Identifier: MIT
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import re
import sys

EARTH_RADIUS_KM = 6378.137
EARTH_GM_KM = 398600.435507
REFERENCE_FLUX_W_M2 = 1361.0
MAX_INPUT = 128 * 1024


def fields(x, names):
    if not isinstance(x, dict) or set(x) != set(names.split()):
        raise ValueError("Expected exactly these fields: " + names)
    return x


def metric(x, low, high, label):
    if type(x) not in (int, float) or not low <= x <= high:
        raise ValueError(f"{label} must be a finite number in [{low}, {high}]")
    return float(x)


def no_duplicates(items):
    out = {}
    for k, v in items:
        if k in out:
            raise ValueError("Duplicate JSON field: " + k)
        out[k] = v
    return out


def orbit(altitude_km, beta_deg):
    """Return Kepler period (s) and cylindrical shadow half-width (degrees)."""
    radius = EARTH_RADIUS_KM + altitude_km
    period_s = 2 * math.pi * math.sqrt(radius**3 / EARTH_GM_KM)
    sin_beta = abs(math.sin(math.radians(beta_deg)))
    ratio = EARTH_RADIUS_KM / radius
    if sin_beta >= ratio:
        return period_s, 0.0
    cos_beta = math.cos(math.radians(beta_deg))
    return period_s, math.degrees(math.acos(math.sqrt(1 - ratio**2) / cos_beta))


def irradiance(distance_au):
    return REFERENCE_FLUX_W_M2 / distance_au**2


def sunlight_power(c, flux, temp_c):
    efficiency = c['efficiency_ref'] * (1 + c['temp_coefficient_per_c'] * (temp_c - c['reference_temp_c']))
    # Clip the first-order efficiency extension at the physical endpoints.
    efficiency = min(1.0, max(0.0, efficiency))
    return flux * c['area_m2'] * math.cos(math.radians(c['incidence_deg'])) * efficiency if c['incidence_deg'] < 90 else 0.0


def partitions(collectors, half_width):
    bounds = {0.0, 360.0}
    if half_width:
        for c in collectors:
            phase = c['phase_deg']
            bounds.update(((-phase - half_width) % 360, (-phase + half_width) % 360))
    values = sorted(bounds)
    for a, b in zip(values, values[1:]):
        midpoint = (a+b)/2
        light = [i for i, c in enumerate(collectors)
                 if not half_width or abs(((midpoint+c['phase_deg']+180)%360)-180) >= half_width]
        yield a, b, light


def simulate(doc):
    doc = fields(doc, 'altitude altitude_unit beta_deg solar_distance_au demand_w thermal_delta_c collectors')
    val = metric(doc['altitude'],0,100_000_000,'altitude')
    if doc['altitude_unit'] not in ('m','km'):
        raise ValueError('altitude_unit must be m or km')
    altitude = metric(val / (1000 if doc['altitude_unit']=='m' else 1), 150, 100_000, 'altitude_km')
    beta = metric(doc['beta_deg'],-90,90,'beta_deg')
    flux = irradiance(metric(doc['solar_distance_au'],0.5,2,'solar_distance_au'))
    load = metric(doc['demand_w'],0,10_000_000,'demand_w')
    delta = metric(doc['thermal_delta_c'],0,100,'thermal_delta_c')
    raw = doc['collectors']
    if not isinstance(raw,list) or not 1 <= len(raw) <= 256:
        raise ValueError('collectors must have between 1 and 256 entries')
    limits={'area_m2':(0.001,100_000),'efficiency_ref':(0,1),'incidence_deg':(0,180),
            'phase_deg':(-360,360),'reference_temp_c':(-200,200),'nominal_temp_c':(-150,150),
            'temp_coefficient_per_c':(-0.02,0.02)}
    collectors=[]
    seen=set()
    for c in raw:
        fields(c,'id '+' '.join(limits))
        name=c['id']
        if not isinstance(name,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,47}',name) or name in seen:
            raise ValueError('Collector IDs must be valid and unique')
        seen.add(name)
        collectors.append({'id':name,**{k:metric(c[k],a,b,k) for k,(a,b) in limits.items()}})
    period, shadow=orbit(altitude,beta)
    segments=list(partitions(collectors,shadow))
    output={}
    for key,offset in [('cool',-delta),('nominal',0),('warm',delta)]:
        watts=[sunlight_power(c,flux,c['nominal_temp_c']+offset) for c in collectors]
        cover_time=unserved_wh=total_wh=0.0
        minimum=math.inf
        for a,b,light in segments:
            seconds=period*(b-a)/360
            current=math.fsum(watts[i] for i in light)
            minimum=min(minimum,current)
            total_wh+=current*seconds/3600
            unserved_wh+=max(0,load-current)*seconds/3600
            if current>=load:
                cover_time+=seconds
        output[key]=dict(temp_offset_c=offset,total_generated_wh=total_wh,mean_generation_w=total_wh*3600/period,
                         minimum_generation_w=minimum,served_load_time_fraction=min(1.,cover_time/period),
                         energy_deficit_wh=unserved_wh,
                         collectors=[dict(id=c['id'],sunlight_generation_w=w,energy_per_orbit_wh=w*period*(1-shadow/180)/3600)
                                     for c,w in zip(collectors,watts)])
    return dict(schema='sunledger.v1', altitude_km=altitude, beta_deg=beta, irradiance_w_m2=flux, period_s=period,
                shadow_half_angle_deg=shadow, eclipse_fraction=shadow/180, eclipse_duration_s=period*shadow/180,
                sunlight_fraction=1-shadow/180, constant_demand_w=load, phase_segments=len(segments), scenarios=output)


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('scenario',type=Path)
    a=p.parse_args(argv)
    try:
        with a.scenario.open('rb') as f:
            raw=f.read(MAX_INPUT+1)
        if len(raw)>MAX_INPUT:
            raise ValueError('Scenario exceeds 128 KiB')
        print(json.dumps(simulate(json.loads(raw,object_pairs_hook=no_duplicates)),indent=2,allow_nan=False))
    except (OSError,ValueError,OverflowError,RecursionError) as e:
        p.exit(2,f'SunLedger: {e}\n')


if __name__=='__main__':
    main()
