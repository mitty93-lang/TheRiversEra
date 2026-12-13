# SPDX-License-Identifier: MIT
"""LevelLedger, by Adam Joseph Rivers, Synthicsoft Labs LLC."""
import argparse,csv,json,re
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
from pathlib import Path

HEADER=["from","to","backsight_m","foresight_m","distance_m"]
FT=F("0.3048")

def scalar(x):
    if not isinstance(x,str) or not re.fullmatch(r"[+-]?[0-9]{1,6}(?:\.[0-9]{1,6})?",x):
        raise ValueError("expected a decimal with up to six integral and fractional digits")
    return F(x)

def chain(reader):
    if reader.fieldnames!=HEADER:
        raise ValueError("expected CSV header "+",".join(HEADER))
    seen=set()
    start=last=None
    result=[]
    for row in reader:
        if set(row)!=set(HEADER) or any(row[k] is None for k in HEADER):
            raise ValueError("wrong CSV column count")
        a,b=row["from"],row["to"]
        if any(not n or len(n)>80 or not n.isprintable() for n in (a,b)) or a==b:
            raise ValueError("distinct printable point IDs required")
        if start is None:
            start=a
            seen.add(a)
        if last is not None and (last!=a or last==start):
            raise ValueError("observations must be contiguous and stop after a return to start")
        if b in seen and b!=start:
            raise ValueError("an intermediate point was already visited")
        bs,fs,m=map(scalar,(row["backsight_m"],row["foresight_m"],row["distance_m"]))
        if not (-30<=bs<=30 and -30<=fs<=30 and 0<m<=10000) or len(result)>=10000:
            raise ValueError("invalid level readings, distance or record count")
        seen.add(b)
        last=b
        result.append((a,b,bs,fs,m))
    if not result:
        raise ValueError("no observations")
    return result

def sq_tolerance(mode,n,total,k):
    if mode=="distance" and k is not None and 0<k<=100:
        return (k/1000)**2 * (total/1000)
    if mode=="usgs-gage" and k is None:
        return min((F("0.003")*FT)**2*n,(F("0.015")*FT)**2)
    raise ValueError("distance rule needs a positive coefficient <=100 mm/√km; usgs-gage takes no coefficient")

def decimal(x):
    with localcontext() as c:
        c.prec=55
        return D(x.numerator)/x.denominator

def shown(x):
    q=decimal(x) if isinstance(x,F) else x
    return format(abs(q) if q==0 else q,".9f")

def run(legs,start,end,mode,k=None,balance=False):
    if legs[0][0]==legs[-1][1] and end!=start:
        raise ValueError("start and end elevations must match on a closed circuit")
    total=sum(x[-1] for x in legs)
    raw_end=start+sum(x[2]-x[3] for x in legs)
    err=raw_end-end
    limit2=sq_tolerance(mode,len(legs),total,k)
    passes=err*err<=limit2
    adjusted=start
    raw=start
    records=[]
    for a,b,bs,fs,m in legs:
        diff=bs-fs
        raw+=diff
        row={"from":a,"to":b,"distance_m":shown(m),"observed_change_m":shown(diff),"raw_elevation_m":shown(raw)}
        if passes and balance:
            c=-err*m/total
            adjusted+=diff+c
            row.update(distance_weighted_correction_mm=shown(1000*c),balanced_elevation_m=shown(adjusted))
        records.append(row)
    with localcontext() as ctx:
        ctx.prec=55
        limit_mm=1000*decimal(limit2).sqrt()
    return {"criterion":mode,"within_closure_tolerance":passes,"setups":len(legs),
            "distance_m":shown(total),"raw_end_m":shown(raw_end),"known_end_m":shown(end),
            "observed_minus_known_mm":shown(1000*err),"tolerance_mm":shown(limit_mm),
            "balance_applied":passes and balance,"setups_detail":records}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("observations",type=Path)
    p.add_argument("--start-m",required=True);p.add_argument("--end-m",required=True)
    p.add_argument("--criterion",choices=["distance","usgs-gage"],required=True)
    p.add_argument("--mm-per-sqrt-km");p.add_argument("--balance",action="store_true")
    a=p.parse_args(argv)
    try:
        if a.observations.stat().st_size>2_000_000: raise ValueError("input exceeds 2 MB")
        with a.observations.open(encoding="utf-8-sig",newline="") as f:
            legs=chain(csv.DictReader(f,strict=True))
        report=run(legs,scalar(a.start_m),scalar(a.end_m),a.criterion,
                   None if a.mm_per_sqrt_km is None else scalar(a.mm_per_sqrt_km),a.balance)
    except (OSError,ValueError,ArithmeticError,csv.Error) as e:
        p.exit(2,f"levelledger: {e}\n")
    print(json.dumps(report,indent=2,ensure_ascii=True))
    return 0
if __name__=="__main__": raise SystemExit(main())
