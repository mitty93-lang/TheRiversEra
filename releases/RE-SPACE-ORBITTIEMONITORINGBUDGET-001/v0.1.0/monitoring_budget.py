"""Exact minimum monitoring mask for a finite outage/loss scenario support."""
import json
import sys
from itertools import combinations


def _trace(horizon, scenario):
    start, length, loss = scenario
    return tuple((not start <= t < start + length, t == loss) for t in range(horizon))


def minimum_monitoring(horizon, scenarios):
    """Return the unique minimum mask preserving every full history partition."""
    if type(horizon) is not int or not 1 <= horizon <= 48:
        raise ValueError("horizon must be an integer from 1 to 48")
    if not isinstance(scenarios, (list,tuple)) or not 1 <= len(scenarios) <= 256:
        raise ValueError("one to 256 calendars required")
    seen = set()
    for row in scenarios:
        if not isinstance(row,(list,tuple)) or len(row)!=3 or any(type(x) is not int for x in row):
            raise ValueError("calendars must be integer [outage_start,outage_length,loss_slot]")
        start, length, loss = row
        if not 0 <= start < horizon or not 1 <= length <= horizon-start or not 0 <= loss < horizon:
            raise ValueError("calendar event outside horizon")
        seen.add(tuple(row))
    calendars = [(-1,0,-1), *sorted(seen)]
    traces = [_trace(horizon, row) for row in calendars]
    witness = {}
    for (i,a),(j,b) in combinations(enumerate(traces),2):
        for t,(x,y) in enumerate(zip(a,b)):
            if x != y:
                if not x[0] and not y[0]:
                    witness.setdefault(t, {"slot": t, "calendar_a": calendars[i], "calendar_b": calendars[j]})
                break
    return {"minimum_slots": sorted(witness), "cardinality":len(witness), "witnesses":[witness[t] for t in sorted(witness)], "calendar_count":len(calendars)}


def main():
    if len(sys.argv)!=2:
        raise SystemExit("usage: python monitoring_budget.py INPUT.json")
    try:
        with open(sys.argv[1], "rb") as q:
            body=q.read(65537)
        if len(body)>65536:
            raise ValueError("input is larger than 64 KiB")
        v=json.loads(body)
        if not isinstance(v,dict) or set(v)!={"horizon","scenarios"}:
            raise ValueError("expected horizon and scenarios")
        print(json.dumps(minimum_monitoring(**v),sort_keys=True))
    except (ValueError, OSError, TypeError) as exc:
        raise SystemExit(str(exc))


if __name__=="__main__":
    main()
