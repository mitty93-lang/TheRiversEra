"""Compile NOAA standard-unit daily station exports into audited billing weather inputs."""
import argparse,csv,datetime as dt,hashlib,io,json,re
from fractions import Fraction as F
from pathlib import Path

REQUIRED={"STATION","DATE","TMAX","TMIN","TMAX_ATTRIBUTES","TMIN_ATTRIBUTES"}

def date(s):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",s):
        raise ValueError("dates must be YYYY-MM-DD")
    return dt.date.fromisoformat(s)

def decimal(s):
    if not re.fullmatch(r"[+-]?[0-9]{1,4}(?:\.[0-9]{1,4})?",s):
        raise ValueError("invalid Fahrenheit decimal")
    return F(s)

def read(p):
    with Path(p).open("rb") as f: raw=f.read(4_000_001)
    if len(raw)>4_000_000: raise ValueError("input exceeds 4 MB")
    return raw,csv.DictReader(io.StringIO(raw.decode("utf-8-sig"),newline=""),strict=True)

def compile_weather(weather,bills,base):
    wr, rows=read(weather)
    br, periods=read(bills)
    if rows.fieldnames is None or not REQUIRED.issubset(rows.fieldnames) or len(set(rows.fieldnames))!=len(rows.fieldnames):
        raise ValueError("expected NOAA CSV with unique headers and both quality attributes")
    if periods.fieldnames!=["bill_id","start","end_exclusive"]:
        raise ValueError("bill header must be bill_id,start,end_exclusive")
    stations=set()
    observations={}
    for row in rows:
        if None in row or any(row[k] is None for k in REQUIRED): raise ValueError("malformed weather CSV row")
        station=row["STATION"]
        if not re.fullmatch(r"[A-Za-z0-9]{1,24}",station): raise ValueError("invalid station identifier")
        stations.add(station)
        day=date(row["DATE"])
        if day in observations: raise ValueError(f"duplicate station-date {day}")
        if not row["TMAX"] or not row["TMIN"]:
            observations[day]=(None,"missing-temperature")
            continue
        flags=[row[k].split(",") for k in ("TMAX_ATTRIBUTES","TMIN_ATTRIBUTES")]
        if any(len(f)<3 or f[1] for f in flags):
            observations[day]=(None,"quality-flag-or-unknown")
            continue
        hi,lo=decimal(row["TMAX"]),decimal(row["TMIN"])
        if lo>hi or lo<-130 or hi>140:
            observations[day]=(None,"invalid-extrema")
            continue
        observations[day]=((hi+lo)/2,None)
    if len(stations)!=1: raise ValueError("expected data from exactly one weather station")
    windows=[]
    ids=set()
    for row in periods:
        if None in row or any(x is None for x in row.values()) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}",row["bill_id"]):
            raise ValueError("invalid bill row or ID")
        ident=row["bill_id"]
        a,b=date(row["start"]),date(row["end_exclusive"])
        if ident in ids or not 1<=(b-a).days<=366: raise ValueError("bill IDs must be unique and windows 1–366 days")
        ids.add(ident)
        windows.append((a,b,ident))
    if not 1<=len(windows)<=500: raise ValueError("expected 1–500 bills")
    windows.sort()
    result=[]
    prior=None
    for a,b,ident in windows:
        if prior is not None and a<prior: raise ValueError("overlapping bill windows")
        prior=b
        heat=cool=F(0)
        exceptions=[]
        for i in range((b-a).days):
            day=a+dt.timedelta(days=i)
            mean,cause=observations.get(day,(None,"station-date-absent"))
            if cause:
                exceptions.append({"date":str(day),"reason":cause})
                continue
            heat+=max(F(0),base-mean)
            cool+=max(F(0),mean-base)
        result.append({"bill_id":ident,"start":str(a),"end_exclusive":str(b),
            "expected_days":(b-a).days,"usable_days":(b-a).days-len(exceptions),
            "heating_degree_days_F":None if exceptions else str(heat),
            "cooling_degree_days_F":None if exceptions else str(cool),
            "observed_only_heating_degree_days_F":str(heat),"observed_only_cooling_degree_days_F":str(cool),
            "status":"incomplete" if exceptions else "complete","exceptions":exceptions})
    return {"schema":"degreebill/1","station":next(iter(stations)),"base_F":str(base),
        "weather_sha256":hashlib.sha256(wr).hexdigest(),"bill_windows_sha256":hashlib.sha256(br).hexdigest(),"bills":result}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("weather_csv");p.add_argument("bills_csv");p.add_argument("--base-F",default="65")
    p.add_argument("--require-complete",action="store_true")
    a=p.parse_args()
    try:
        out=compile_weather(a.weather_csv,a.bills_csv,decimal(a.base_F))
    except (ValueError,OSError,csv.Error) as e: p.error(str(e))
    print(json.dumps(out,sort_keys=True,indent=2))
    return int(a.require_complete and any(b["exceptions"] for b in out["bills"]))

if __name__=="__main__": raise SystemExit(main())
