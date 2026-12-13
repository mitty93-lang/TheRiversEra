#!/usr/bin/env python3
"""CycleSNR phase-aligned instrument signal qualification."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import statistics
import sys

CREDIT = "Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
MAX_SAMPLES = 8000
MAX_LINE = 400000
MAX_CAL = 512
MAX_ROWS = 100000

def fail(message):
    raise ValueError(message)

def lines(path, width=None):
    with Path(path).open("rt",encoding="utf-8",newline="") as f:
        index = 0
        while raw := f.readline(MAX_LINE + 1):
            index += 1
            if index > MAX_ROWS or len(raw) > MAX_LINE:
                fail("input exceeds row or line limit")
            items = raw.rstrip("\r\n").split("\t")
            if not 2 <= len(items) <= MAX_SAMPLES or width not in (None,len(items)):
                fail(f"row {index}: inconsistent or unsupported cycle length")
            try:
                values = [float(x) for x in items]
            except ValueError as e:
                raise ValueError(f"row {index}: invalid numeric sample") from e
            if any(not math.isfinite(v) or abs(v) > 1e12 for v in values):
                fail(f"row {index}: samples must be finite with magnitude ≤ 10^12")
            yield index,values
    if not index:
        fail("input is empty")

def reference(path):
    result = []
    width = None
    for n,row in lines(path):
        width = width or len(row)
        if n > MAX_CAL or len(row)!=width:
            fail("reference requires consistent rows and at most 512 cycles")
        result.append(row)
    if len(result)<3:
        fail("reference requires at least three cycles")
    return result

def fit(path, rate):
    if not math.isfinite(rate) or not 0 < rate <= 1e7:
        fail("sampling rate must be positive and finite")
    rows = reference(path)
    template = [statistics.median(v) for v in zip(*rows)]
    center = statistics.fmean(template)
    signal = math.sqrt(statistics.fmean((x-center)**2 for x in template))
    return {"schema":"cyclesnr.reference.v1","reference_rows":len(rows),
            "reference_sha256":hashlib.sha256(Path(path).read_bytes()).hexdigest(),
            "sample_rate_hz":rate,"template":template,"centered_reference_rms":signal}

def load(path):
    with Path(path).open("rb") as f:
        b=f.read(500001)
    if len(b)>500000:
        fail("reference JSON exceeds size limit")
    candidate=json.loads(b)
    if not isinstance(candidate,dict) or candidate.get("schema")!="cyclesnr.reference.v1":
        fail("invalid reference schema")
    template=candidate.get("template")
    if not isinstance(template,list) or not 2 <= len(template) <= MAX_SAMPLES or any(type(v) not in (int,float) or not math.isfinite(v) or abs(v)>1e12 for v in template):
        fail("invalid template")
    power=candidate.get("centered_reference_rms")
    if type(power) not in (int,float) or not math.isfinite(power) or power<0:
        fail("invalid centered reference RMS")
    center=statistics.fmean(template)
    expected=math.sqrt(statistics.fmean((x-center)**2 for x in template))
    if not math.isclose(power,expected,rel_tol=1e-12,abs_tol=0):
        fail("reference RMS does not match template")
    return candidate

def score(model, values, minimum):
    template=model["template"]
    residual = [x-y for x,y in zip(values,template)]
    bias=statistics.fmean(residual)
    rmse=math.sqrt(statistics.fmean(d*d for d in residual))
    signal=model["centered_reference_rms"]
    if signal==0:
        value,status=None,"flat_reference"
    elif rmse==0:
        value,status=None,"exact_match"
    else:
        value=20*(math.log10(signal)-math.log10(rmse))
        status="review" if value<minimum else "within_threshold"
    return {"quality_db":value,"residual_rms":rmse,"offset":bias,"status":status}

def main(argv=None):
    print(CREDIT,file=sys.stderr)
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    ref=sub.add_parser("fit")
    ref.add_argument("reference")
    ref.add_argument("--sample-rate-hz",required=True,type=float)
    check=sub.add_parser("score")
    check.add_argument("model")
    check.add_argument("cycles")
    check.add_argument("--minimum-db",required=True,type=float)
    args=parser.parse_args(argv)
    try:
        if args.command=="fit":
            print(json.dumps(fit(args.reference,args.sample_rate_hz),sort_keys=True,allow_nan=False))
        else:
            if not math.isfinite(args.minimum_db):
                fail("minimum score must be finite")
            m=load(args.model)
            for n,row in lines(args.cycles,len(m["template"])):
                result=score(m,row,args.minimum_db)
                print(json.dumps({"cycle":n,**result},sort_keys=True,allow_nan=False))
    except (OSError,ValueError,OverflowError) as e:
        parser.exit(2,f"{e}\n")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
