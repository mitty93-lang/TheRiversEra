"""Check numerical convergence against an independently known value."""
from argparse import ArgumentParser
from fractions import Fraction
import json
import math
from pathlib import Path
import sys


def exact(v):
    if type(v) not in (int,str) or len(str(v))>32:
        raise ValueError("exact numbers must be integers or rational strings")
    x=Fraction(v)
    if abs(x)>10**12:
        raise ValueError("number outside supported bounds")
    return x


def assess(d):
    target=exact(d["reference"])
    power=d["expected_order"]
    if type(power) is not int or not 1<=power<=12:
        raise ValueError("expected integer order must be 1–12")
    slack=exact(d["relative_slack"])
    if not 0<=slack<1: raise ValueError("relative slack must be 0 to less than 1")
    points=d["levels"]
    if not isinstance(points,list) or not 3<=len(points)<=100:
        raise ValueError("3–100 refinement levels required")
    series=[(exact(r["h"]),abs(exact(r["approx"])-target)) for r in points]
    if min(h for h,e in series)<=0 or any(a[0]<=b[0] for a,b in zip(series,series[1:])):
        raise ValueError("step sizes must be strictly decreasing and positive")
    result=[]
    for (a,e),(b,f) in zip(series,series[1:]):
        estimate=None
        if not e:
            status="both_exact" if not f else "zero_then_nonzero"
        elif not f:
            status="finer_exact"
        else:
            # Compare exact refinement against the expected reduction, allowing
            # multiplicative slack around its ideal finer/coarser error ratio.
            expected=(b/a)**power
            actual=f/e
            estimate=round(math.log(float(e/f))/math.log(float(a/b)),8) if float(a/b)>1 else None
            status="matches_order" if expected*(1-slack)<=actual<=expected*(1+slack) else "outside_order_band"
        result.append(dict(coarse_step=str(a),finer_step=str(b),coarse_error=str(e),
                           finer_error=str(f),order_estimate=estimate,status=status))
    hold=any(x["status"] in {"outside_order_band","zero_then_nonzero"} for x in result)
    return dict(expected_order=power,comparisons=result,status="hold" if hold else "pass")


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument("series",type=Path)
    a=p.parse_args()
    try:
        with a.series.open("rb") as f: raw=f.read(200001)
        if len(raw)>200000: raise ValueError("input too large")
        r=assess(json.loads(raw))
    except (ValueError,KeyError,TypeError,OSError,ZeroDivisionError,RecursionError) as exc:
        print(f"Input error: {exc}",file=sys.stderr)
        return 2
    print(json.dumps(r,sort_keys=True,indent=2))
    return int(r["status"]=="hold")


if __name__=="__main__":
    sys.exit(main())
