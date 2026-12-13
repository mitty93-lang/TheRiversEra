# SPDX-License-Identifier: MIT
"""ThermalHarvest, attributed to Adam Joseph Rivers, Synthicsoft Labs LLC."""
import argparse
import csv
from datetime import date, timedelta
from decimal import Decimal as D
import json
from pathlib import Path
import sys

DAY = timedelta(days=1)

def number(raw):
    if not isinstance(raw, str) or len(raw) > 24:
        raise ValueError("temperature or threshold missing/too long")
    n = D(raw)
    if not n.is_finite() or not -200 <= n <= 1000000 or n.as_tuple().exponent < -6:
        raise ValueError("expected a finite decimal with up to six decimal places")
    return n

def instant(raw):
    d = date.fromisoformat(raw)
    if d.isoformat() != raw:
        raise ValueError("dates must be YYYY-MM-DD")
    return d

def accumulate(reader, start, end, base, cap, threshold):
    if not -200 <= base < cap <= 200 or threshold <= 0:
        raise ValueError("require -200 <= base < cap <= 200 and threshold > 0")
    days = (end-start).days+1
    if not 1 <= days <= 3660:
        raise ValueError("inclusive window must span 1 to 3660 days")
    if reader.fieldnames != ["date","tmin_f","tmax_f"]:
        raise ValueError("CSV header must be date,tmin_f,tmax_f")
    readings = {}
    for line,row in enumerate(reader,2):
        if set(row) != set(reader.fieldnames):
            raise ValueError(f"line {line}: incorrect number of columns")
        day = instant(row["date"])
        if not start <= day <= end or day in readings:
            raise ValueError(f"line {line}: repeated or out-of-window date")
        lo,hi = number(row["tmin_f"]),number(row["tmax_f"])
        if not -200 <= lo <= hi <= 200:
            raise ValueError(f"line {line}: require -200 <= tmin_f <= tmax_f <= 200")
        readings[day] = (lo,hi)
    floor = ceiling = D(0)
    first_possible = first_certain = None
    rows = []
    clamp = lambda t: max(base,min(cap,t))
    for i in range(days):
        day = start + i*DAY
        if day in readings:
            lo,hi = map(clamp,readings[day])
            credit = (lo+hi)/2-base
            floor += credit
            ceiling += credit
        else:
            credit = None
            ceiling += cap-base
        if first_possible is None and ceiling >= threshold:
            first_possible = day.isoformat()
        if first_certain is None and floor >= threshold:
            first_certain = day.isoformat()
        rows.append([day.isoformat(), None if credit is None else format(credit,"f"),
                    format(floor,"f"),format(ceiling,"f")])
    return {"units":"°F·day","method":"bounded-midpoint","base_f":format(base,"f"),
           "cap_f":format(cap,"f"),"threshold_f_day":format(threshold,"f"),
           "days_observed":len(readings),"days_missing":days-len(readings),
           "first_possible_crossing":first_possible,"first_certain_crossing_by":first_certain,
           "exact_crossing":first_possible if first_possible == first_certain else None,
           "columns":["date","observed_credit","cumulative_low","cumulative_high"],"daily":rows}

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv",type=Path)
    p.add_argument("--start",required=True)
    p.add_argument("--end",required=True)
    p.add_argument("--base",default="50")
    p.add_argument("--cap",default="86")
    p.add_argument("--threshold",required=True)
    a=p.parse_args(argv)
    try:
        if a.csv.stat().st_size>2_000_000:
            raise ValueError("CSV exceeds 2 MB")
        with a.csv.open(encoding="utf-8-sig",newline="") as f:
            report=accumulate(csv.DictReader(f,strict=True),instant(a.start),instant(a.end),
                              number(a.base),number(a.cap),number(a.threshold))
    except (OSError,ValueError,TypeError,ArithmeticError,csv.Error) as e:
        p.exit(2,f"thermalharvest: {e}\n")
    print(json.dumps(report,ensure_ascii=True,indent=2))
    return 0

if __name__=="__main__":
    sys.exit(main())
