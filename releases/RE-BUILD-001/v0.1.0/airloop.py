"""AirLoop Planner: a single-zone indoor carbon dioxide mass-balance planner.
Copyright (c) 2026 Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
Licensed under MIT.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import re

MAX_BYTES = 128 * 1024


def keys(x, exact):
    if not isinstance(x, dict) or set(x) != set(exact.split()):
        raise ValueError('Expected exactly these fields: '+exact)
    return x


def value(x, lo, hi, label):
    if type(x) not in (int, float) or not lo <= x <= hi:
        raise ValueError(f'{label}: expected a finite number from {lo} to {hi}')
    return float(x)


def pairs(xs):
    result = {}
    for k, v in xs:
        if k in result:
            raise ValueError('Duplicate JSON key: '+k)
        result[k] = v
    return result


def airflow(q, volume):
    q = keys(q, 'value unit')
    n = value(q['value'], 0, 100_000_000, 'airflow')
    unit = q['unit']
    if unit == 'm3/h':
        result = n
    elif unit == 'L/s':
        result = 3.6 * n
    elif unit == 'ACH':
        result = n * volume
    else:
        raise ValueError('Airflow unit must be m3/h, L/s or ACH')
    return value(result / volume, 0, 300, 'converted air changes per hour') * volume


def segment(y, ambient, source, ach, hours, threshold):
    """Evaluate dC/dt=source+ach*(ambient-C); input time is hours."""
    slope = source + ach * (ambient - y)
    a = ach * hours
    if a == 0:
        e, integ = hours, hours*hours/2
    elif a < 1e-4:
        e = hours * (1-a/2+a*a/6-a**3/24)
        integ = hours*hours * (0.5-a/6+a*a/24-a**3/120)
    else:
        e = -math.expm1(-a)/ach
        integ = (hours-e)/ach
    end = y + slope*e
    area = y*hours + slope*integ
    above = 0.0
    crossing = None
    if y > threshold and end > threshold:
        above = hours
    elif (y > threshold) != (end > threshold):
        if threshold == y:
            crossing = 0.0
        elif threshold == end:
            crossing = hours
        elif ach == 0 or a < 1e-12:
            crossing = (threshold-y)/slope
        else:
            fraction = ach * (threshold-y) / slope
            crossing = -math.log1p(-fraction)/ach if fraction < 1 else hours
        crossing = min(hours,max(0,crossing))
        above = crossing if y > threshold else hours-crossing
    return end, area, above, crossing


def audit(doc):
    keys(doc,'room initial_ppm outdoor_ppm threshold_ppm baseline_airflow stages')
    room = keys(doc['room'],'value unit')
    vol = value(room['value'],0,20_000_000,'room volume')
    if room['unit']=='ft3':
        vol *= 0.028316846592
    elif room['unit'] != 'm3':
        raise ValueError('Room volume unit must be m3 or ft3')
    vol=value(vol,1,500_000,'room volume m3')
    initial=value(doc['initial_ppm'],0,100_000,'initial ppm')
    ambient=value(doc['outdoor_ppm'],0,100_000,'outdoor ppm')
    threshold=value(doc['threshold_ppm'],0,100_000,'user threshold ppm')
    baseline=airflow(doc['baseline_airflow'],vol)
    if not isinstance(doc['stages'],list) or not 1<=len(doc['stages'])<=512:
        raise ValueError('Provide 1–512 stages')
    stages=[]
    ids=set()
    for item in doc['stages']:
        s=keys(item,'id minutes occupants generation_ml_s_person airflow')
        name=s['id']
        if not isinstance(name,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,47}',name) or name in ids:
            raise ValueError('Unique short stage IDs are required')
        ids.add(name)
        hours=value(s['minutes'],1/60,1440,'stage minutes')/60
        n=s['occupants']
        if type(n) is not int or not 0<=n<=100_000:
            raise ValueError('Occupants must be an integer from 0 to 100000')
        gen=value(s['generation_ml_s_person'],0,250,'generation mL/s per person')
        source=3600*gen*n/vol  # mL to m³ and fraction to ppm cancel exactly.
        stages.append((name,hours,n,source,airflow(s['airflow'],vol)))
    if math.fsum(s[1] for s in stages) > 168:
        raise ValueError('The total horizon must be at most 168 hours')

    def branch(staged):
        t=0.0; y=initial; outputs=[]; area=above=0.0; maximum=y
        for name,hours,n,source,change in stages:
            q=change if staged else baseline
            a=q/vol
            end, integral, exceeds, crossing=segment(y,ambient,source,a,hours,threshold)
            if max(y,end) > 10_000:
                raise ValueError('Modeled concentration exceeds the 10000 ppm dilute-tracer calculation range')
            outputs.append({'id':name,'start_min':t*60,'end_min':(t+hours)*60,
                            'occupants':n,'airflow_m3_h':q,'outdoor_air_changes_h':a,
                            'start_ppm':y,'end_ppm':end,'threshold_minutes':exceeds*60,
                            'crossing_min':None if crossing is None else (t+crossing)*60})
            t+=hours
            area+=integral
            above+=exceeds
            y=end
            maximum=max(maximum,y)
        return {'end_ppm':y,'maximum_ppm':maximum,'cumulative_ppm_hours':area,
                'time_weighted_mean_ppm':area/t,'threshold_minutes':above*60,'stages':outputs}
    return {'schema':'airloop.v1','room_volume_m3':vol,'outdoor_ppm':ambient,'threshold_ppm':threshold,
            'baseline':branch(False),'staged':branch(True)}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('scenario',type=Path)
    a=p.parse_args(argv)
    try:
        with a.scenario.open('rb') as f:
            data=f.read(MAX_BYTES+1)
        if len(data)>MAX_BYTES:
            raise ValueError('Scenario exceeds 128 KiB')
        print(json.dumps(audit(json.loads(data,object_pairs_hook=pairs)),indent=2,allow_nan=False))
    except (OSError,ValueError,RecursionError,OverflowError) as e:
        p.exit(2,f'AirLoop Planner: {e}\n')


if __name__=='__main__':
    main()
