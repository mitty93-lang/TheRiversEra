"""Audit two saved USGS ComCat exports without network requests."""
import argparse,csv,datetime as dt, decimal,hashlib,io,json,re
from pathlib import Path

EPOCH=dt.datetime(1970,1,1,tzinfo=dt.timezone.utc)
FIELDS=("origin_ms","updated_ms","longitude","latitude","depth_km","magnitude","magnitude_type","event_type")

def read(p):
    with Path(p).open("rb") as f: raw=f.read(12_000_001)
    if len(raw)>12_000_000: raise ValueError("input exceeds 12 MB")
    return raw,hashlib.sha256(raw).hexdigest()

def unique(pairs):
    r={}
    for k,v in pairs:
        if k in r: raise ValueError("duplicate JSON key "+k)
        r[k]=v
    return r

def time(s):
    if not isinstance(s,str) or not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,3})?Z",s):
        raise ValueError("CSV event time must be UTC in ISO timestamp with up to millisecond precision")
    delta=dt.datetime.fromisoformat(s[:-1]+"+00:00")-EPOCH
    return (delta.days*86400+delta.seconds)*1000+delta.microseconds//1000

def d(x,lower,upper):
    if x is None or x=="": return None
    if isinstance(x,bool): raise ValueError("boolean numeric field")
    if not re.fullmatch(r"[+-]?\d{1,7}(?:\.\d{1,12})?(?:[eE][+-]?\d{1,2})?",str(x)):
        raise ValueError("invalid numeric field")
    v=decimal.Decimal(str(x))
    if not lower<=v<=upper: raise ValueError("numeric field out of range")
    return v

def ms(x):
    if type(x) is not int or not -30_000_000_000_000<=x<=30_000_000_000_000: raise ValueError("invalid epoch time")
    return x

def kind(x):
    if x is None or x=="": return None
    if not isinstance(x,str) or len(x)>125 or not x.isprintable(): raise ValueError("invalid event classification")
    return x

def add(table,i,values):
    if not isinstance(i,str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,80}",i):
        raise ValueError("invalid event ID")
    if i in table: raise ValueError("duplicate event ID "+i)
    table[i]=dict(zip(FIELDS,values))

def csv_events(raw):
    rows=csv.DictReader(io.StringIO(raw.decode("utf-8-sig"),newline=""),strict=True)
    needed={"id","time","updated","longitude","latitude","depth","mag","magType","type"}
    if rows.fieldnames is None or len(set(rows.fieldnames))!=len(rows.fieldnames) or not needed.issubset(rows.fieldnames):
        raise ValueError("expected unique USGS CSV names")
    events={}
    for x in rows:
        if None in x or any(x[k] is None for k in needed): raise ValueError("malformed CSV row")
        add(events,x["id"],(time(x["time"]),time(x["updated"]),d(x["longitude"],-180,180),d(x["latitude"],-90,90),
          d(x["depth"],-100,1000),d(x["mag"],-10,15),kind(x["magType"]),kind(x["type"])))
    return events

def geo_events(raw):
    obj=json.loads(raw,parse_float=decimal.Decimal,object_pairs_hook=unique)
    if obj["type"]!="FeatureCollection" or not isinstance(obj["features"],list): raise ValueError("expected GeoJSON FeatureCollection")
    n=obj.get("metadata",{}).get("count")
    if n is not None and (type(n) is not int or n!=len(obj["features"])): raise ValueError("GeoJSON metadata count mismatch")
    events={}
    for x in obj["features"]:
        if x["type"]!="Feature" or x["geometry"]["type"]!="Point": raise ValueError("expected Point features")
        lon,lat,depth=x["geometry"]["coordinates"]; p=x["properties"]
        add(events,x["id"],(ms(p["time"]),ms(p["updated"]),d(lon,-180,180),d(lat,-90,90),
          d(depth,-100,1000),d(p["mag"],-10,15),kind(p["magType"]),kind(p["type"])))
    return events

def representation(v):
    return str(v) if isinstance(v,decimal.Decimal) else v

def audit(csv_path,geo_path):
    c,ch=read(csv_path);g,gh=read(geo_path)
    a,b=csv_events(c),geo_events(g)
    shared=sorted(a.keys()&b.keys())
    one=sorted(a.keys()-b.keys());two=sorted(b.keys()-a.keys())
    changed={}
    absent={}
    for i in shared:
        delta={k:{"csv":representation(a[i][k]),"geojson":representation(b[i][k])} for k in FIELDS if a[i][k]!=b[i][k]}
        missing=[k for k in FIELDS if a[i][k] is None or b[i][k] is None]
        if delta: changed[i]=delta
        if missing: absent[i]=missing
    status="review" if one or two or changed or absent else "aligned" if shared else "empty"
    return {"schema":"seismicledger/1","status":status,"csv_sha256":ch,"geojson_sha256":gh,
      "csv_events":len(a),"geojson_events":len(b),"shared_events":len(shared),"compared_fields":len(shared)*len(FIELDS),
      "csv_only":one,"geojson_only":two,"field_differences":changed,"unavailable_fields":absent}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv");p.add_argument("geojson");p.add_argument("--strict",action="store_true")
    a=p.parse_args()
    try: r=audit(a.csv,a.geojson)
    except (csv.Error,ValueError,KeyError,TypeError,AttributeError,decimal.InvalidOperation,OSError) as e: p.error(str(e))
    print(json.dumps(r,sort_keys=True,indent=2))
    return int(a.strict and r["status"]!="aligned")

if __name__=="__main__": raise SystemExit(main())
