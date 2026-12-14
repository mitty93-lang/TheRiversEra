"""Reconcile hourly and daily NASA POWER solar resource files before use in models."""
import argparse,datetime as dt,hashlib,json,re
from fractions import Fraction as F
from pathlib import Path

SERIES="ALLSKY_SFC_SW_DWN"
HOURLY="Wh/m^2"
DAILY="kW-hr/m^2/day"

def unique(pairs):
    out={}
    for k,v in pairs:
        if k in out:raise ValueError("duplicate JSON key "+k)
        out[k]=v
    return out

def no_constant(s):raise ValueError("not a finite JSON value: "+s)

def load(path):
    with Path(path).open("rb") as f:b=f.read(8_000_001)
    if not 1<=len(b)<=8_000_000:raise ValueError("expected nonempty file no larger than 8 MB")
    return json.loads(b,object_pairs_hook=unique,parse_float=F,parse_constant=no_constant),hashlib.sha256(b).hexdigest()

def day(k):
    if not isinstance(k,str) or not re.fullmatch(r"[0-9]{8}",k):raise ValueError("date key must be YYYYMMDD")
    return dt.date(int(k[:4]),int(k[4:6]),int(k[6:8]))

def parse(o,kind,unit):
    if o["geometry"]["type"]!="Point" or not 2<=len(o["geometry"]["coordinates"])<=3:
        raise ValueError("expected point dataset")
    xy=tuple(o["geometry"]["coordinates"][:2])
    if any(type(z) not in (int,F) for z in xy) or not (-180<=xy[0]<=180 and -90<=xy[1]<=90):
        raise ValueError("invalid coordinate")
    h=o["header"]
    if h["time_standard"]!="UTC" or h["api"]["name"]!=f"POWER {kind} API":
        raise ValueError("require matching NASA POWER API type and explicit UTC")
    sources=h["sources"]
    if not isinstance(sources,list) or not sources or any(not isinstance(y,str) or not y for y in sources):
        raise ValueError("source record metadata missing")
    if o["parameters"][SERIES]["units"]!=unit:
        raise ValueError("wrong irradiance unit")
    first,last=day(h["start"]),day(h["end"])
    if not 0<=(last-first).days<=366:raise ValueError("expect at most 367 inclusive UTC dates")
    return xy,first,last,tuple(sorted(sources)),h["fill_value"],o["properties"]["parameter"][SERIES]

def observations(data,first,last,kind,fill):
    if not isinstance(data,dict):raise ValueError("expected timestamp-to-value object")
    expected_len=10 if kind=="hourly" else 8
    result={}
    for k,v in data.items():
        if len(k)!=expected_len or not k.isdigit():raise ValueError("malformed data timestamp")
        d=day(k[:8]);i=int(k[8:]) if kind=="hourly" else 0
        if not first<=d<=last or i>23:raise ValueError("timestamp outside manifest")
        if type(v) not in (int,F) and v is not None:raise ValueError("unknown solar record value")
        if v is None or v==fill:result[d,i]=None
        elif v<0 or v>(2000 if kind=="hourly" else 30):raise ValueError("solar reading outside supported units/range")
        else:result[d,i]=F(v)
    return result

def decimal(x):
    if x is None:return None
    q=round(x*1_000_000)
    return f"{'-' if q<0 else ''}{abs(q)//1_000_000}.{abs(q)%1_000_000:06d}"

def audit(hourly,daily,tol):
    if not 0<=tol<=1:raise ValueError("tolerance must be 0–1 kWh/m2")
    ar,ah=load(hourly);br,bh=load(daily)
    a=parse(ar,"Hourly",HOURLY);b=parse(br,"Daily",DAILY)
    if a[:4]!=b[:4]:raise ValueError("same location, date bounds and source collection required")
    xy,start,end,sources=a[:4]
    h=observations(a[-1],start,end,"hourly",a[-2]);d=observations(b[-1],start,end,"daily",b[-2])
    rows=[]; exact_total=F(0)
    for j in range((end-start).days+1):
        x=start+dt.timedelta(days=j)
        absent=[i for i in range(24) if h.get((x,i)) is None]
        measured_count=24-len(absent)
        partial=sum(h[x,i] for i in range(24) if i not in absent)/F(1000)
        actual=None if absent else partial
        if actual is not None: exact_total+=actual
        official=d.get((x,0))
        difference=actual-official if actual is not None and official is not None else None
        state="hourly-incomplete" if absent else "daily-missing" if official is None else "match" if abs(difference)<=tol else "mismatch"
        rows.append({"date_utc":str(x),"status":state,"accepted_hours":measured_count,"missing_hours_utc":absent,
                    "daily_from_hourly_kwh_m2":decimal(actual),"partial_hourly_kwh_m2":decimal(partial),
                    "nasa_daily_kwh_m2":decimal(official),"delta_kwh_m2":decimal(difference)})
    complete=all(r["status"]=="match" for r in rows)
    return {"schema":"solarspan/1","point_lon_lat":[str(F(v)) for v in xy],"temporal_basis":"UTC",
            "parameter":SERIES,"source_collections":sources,"hourly_sha256":ah,"daily_sha256":bh,"tolerance_kwh_m2":decimal(tol),
            "all_days_match":complete,"matched_days":sum(r["status"]=="match" for r in rows),
            "range_total_kwh_m2":decimal(exact_total) if complete else None,
            "daily":rows}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("hourly");p.add_argument("daily");p.add_argument("--tolerance-kwh-m2",default="0.003")
    p.add_argument("--require-match",action="store_true")
    a=p.parse_args()
    try:
        if not re.fullmatch(r"[0-9](?:\.[0-9]{1,6})?",a.tolerance_kwh_m2):raise ValueError("invalid decimal tolerance")
        r=audit(a.hourly,a.daily,F(a.tolerance_kwh_m2))
    except (ValueError,TypeError,KeyError,AttributeError,OSError) as e:p.error(str(e))
    print(json.dumps(r,sort_keys=True,indent=2))
    return int(a.require_match and not r["all_days_match"])

if __name__=="__main__":raise SystemExit(main())
