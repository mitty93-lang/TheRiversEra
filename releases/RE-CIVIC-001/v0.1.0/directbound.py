"""Find direct rides from an exact GTFS schedule date and physical stop pair."""
import argparse,csv,datetime as dt,hashlib,io,json,re,zipfile
from collections import Counter,defaultdict
from pathlib import Path

MAX_COMPRESSED=120_000_000
MAX_MEMBER=250_000_000

def rows(z,name,needed,optional=False):
    matches=[i for i in z.infolist() if i.filename==name]
    if not matches and optional: return
    if len(matches)!=1 or matches[0].file_size>MAX_MEMBER: raise ValueError("missing, duplicate, or oversized member: "+name)
    with z.open(matches[0]) as f:
        rr=csv.DictReader(io.TextIOWrapper(f,encoding="utf-8-sig",newline=""),strict=True)
        if not rr.fieldnames or not set(needed).issubset(rr.fieldnames) or len(set(rr.fieldnames))!=len(rr.fieldnames):
            raise ValueError("bad CSV schema: "+name)
        for r in rr:
            if None in r or any(v is None for v in r.values()): raise ValueError("bad row: "+name)
            yield r

def day(s,iso=False):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}" if iso else r"[0-9]{8}",s):
        raise ValueError("invalid service date")
    if not iso:s=s[:4]+"-"+s[4:6]+"-"+s[6:]
    return dt.date.fromisoformat(s)

def second(s):
    if not re.fullmatch(r"[0-9]{2,3}:[0-5][0-9]:[0-5][0-9]",s):
        raise ValueError("invalid schedule time")
    h,m,ss=map(int,s.split(":"))
    if h>167: raise ValueError("schedule time exceeds one service week")
    return h*3600+m*60+ss

def active(z,date):
    daynames="monday tuesday wednesday thursday friday saturday sunday".split()
    on=set(); seen=set(); override={}
    for r in rows(z,"calendar.txt",["service_id","start_date","end_date"]+daynames,True):
        k=r["service_id"]
        if not k or k in seen: raise ValueError("invalid or duplicate base calendar service")
        seen.add(k)
        a,b=day(r["start_date"]),day(r["end_date"])
        if b<a or any(r[n] not in {"0","1"} for n in daynames): raise ValueError("invalid base calendar range/flags")
        if a<=date<=b and r[daynames[date.weekday()]]=="1":on.add(k)
    for r in rows(z,"calendar_dates.txt",["service_id","date","exception_type"],True):
        when=day(r["date"])
        if when!=date: continue
        k=r["service_id"]
        if not k or k in override or r["exception_type"] not in {"1","2"}: raise ValueError("invalid or conflicting service exception")
        override[k]=r["exception_type"]
    if not {"calendar.txt","calendar_dates.txt"}.intersection(z.namelist()): raise ValueError("GTFS service calendar missing")
    return (on-{k for k,v in override.items() if v=="2"})|{k for k,v in override.items() if v=="1"}

def accessible(r,key):
    v=r.get(key,"") or "0"
    if v not in {"0","1","2"}: raise ValueError("invalid accessibility enum")
    return v

def journey(z,origin,dest,date,after,before,wheelchair):
    if origin==dest or after>before: raise ValueError("provide distinct stops and an increasing departure window")
    stops={}
    for r in rows(z,"stops.txt",["stop_id","stop_name"]):
        sid=r["stop_id"]
        if not sid or sid in stops: raise ValueError("invalid or duplicate stop ID")
        stops[sid]=r
    if origin not in stops or dest not in stops: raise ValueError("unknown stop ID")
    aa,bb=stops[origin],stops[dest]
    if any((r.get("location_type","") or "0")!="0" for r in (aa,bb)):
        raise ValueError("select physical stop/platform IDs, not parent stations")
    services=active(z,date)
    zones=sorted({r["agency_timezone"] for r in rows(z,"agency.txt",["agency_timezone"],True) if r["agency_timezone"]})
    trip_map={}
    known=set()
    for r in rows(z,"trips.txt",["trip_id","route_id","service_id"]):
        k=r["trip_id"]
        if not k or k in known: raise ValueError("invalid or duplicate trip ID")
        known.add(k)
        if r["service_id"] in services: trip_map[k]=r
    freq={r["trip_id"] for r in rows(z,"frequencies.txt",["trip_id"],True)}
    hits=defaultdict(list)
    for r in rows(z,"stop_times.txt",["trip_id","stop_id","stop_sequence","arrival_time","departure_time"]):
        k=r["trip_id"]
        if k not in trip_map or r["stop_id"] not in {origin,dest}: continue
        if not re.fullmatch(r"[0-9]{1,9}",r["stop_sequence"]): raise ValueError("invalid stop sequence")
        hits[k].append((int(r["stop_sequence"]),r))
        if len(hits[k])>100: raise ValueError("excessive repeated visits to requested stops")
    legs=[]; skipped=Counter()
    for k,s in hits.items():
        s.sort(key=lambda row:row[0])
        if len({seq for seq,_ in s})!=len(s): raise ValueError("duplicate stop sequence")
        o,dst=[],[]
        unknown=False; conditional=False
        for seq,r in s:
            start=r["stop_id"]==origin
            action=r.get("pickup_type" if start else "drop_off_type","") or "0"
            if action not in {"0","1","2","3"}: raise ValueError("bad pickup/dropoff code")
            if action in {"2","3"}: conditional=True
            if action!="0": continue
            field="departure_time" if start else "arrival_time"
            if not r[field]: unknown=True;continue
            t=second(r[field])
            item=(seq,t,r[field],r.get("timepoint","")=="0")
            (o if start else dst).append(item)
        pairs=[(a,b) for a in o for b in dst if a[0]<b[0] and a[1]<=b[1] and after<=a[1]<=before]
        if not pairs:
            if {r["stop_id"] for _,r in s}=={origin,dest}:
                if unknown: skipped["unspecified-stop-times"]+=1
                if conditional: skipped["conditional-pickup-or-dropoff"]+=1
            continue
        if k in freq: skipped["frequency-based-template"]+=1;continue
        trip=trip_map[k]; access=[accessible(trip,"wheelchair_accessible"),accessible(aa,"wheelchair_boarding"),accessible(bb,"wheelchair_boarding")]
        state="unavailable" if "2" in access else "confirmed-in-feed" if all(x=="1" for x in access) else "unknown"
        if wheelchair and state!="confirmed-in-feed":
            skipped["wheelchair-"+state]+=1;continue
        a,b=min(pairs,key=lambda pair:(pair[0][1],pair[1][1],pair[0][0],pair[1][0]))
        legs.append({"trip_id":k,"route_id":trip["route_id"],"service_id":trip["service_id"],
            "service_departure":a[2],"service_arrival":b[2],"ride_seconds":b[1]-a[1],
            "timing_is_approximate":a[3] or b[3],"wheelchair_status":state,"departure_seconds":a[1],"arrival_seconds":b[1]})
    legs.sort(key=lambda x:(x["departure_seconds"],x["arrival_seconds"],x["trip_id"]))
    return {"service_date":str(date),"agency_timezones":zones,"origin":{"id":origin,"name":aa["stop_name"]},
       "destination":{"id":dest,"name":bb["stop_name"]},"active_service_ids":sorted(services),
       "trip_count":len(legs),"excluded_trip_counts":dict(sorted(skipped.items())),"rides":legs}

def audit(path,origin,dest,date,after,before,wheelchair=False):
    with Path(path).open("rb") as f:
        sha=hashlib.sha256(); size=0
        while chunk:=f.read(1_048_576):
            size+=len(chunk)
            if size>MAX_COMPRESSED: raise ValueError("compressed feed exceeds 120 MB")
            sha.update(chunk)
        f.seek(0)
        with zipfile.ZipFile(f) as z:
            r=journey(z,origin,dest,date,after,before,wheelchair)
    return {"schema":"directbound/1","feed_sha256":sha.hexdigest(),**r}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("feed");p.add_argument("origin");p.add_argument("destination");p.add_argument("service_date")
    p.add_argument("--after",default="00:00:00");p.add_argument("--before",default="47:59:59")
    p.add_argument("--wheelchair",action="store_true");p.add_argument("--require-trip",action="store_true")
    a=p.parse_args()
    try: r=audit(a.feed,a.origin,a.destination,day(a.service_date,True),second(a.after),second(a.before),a.wheelchair)
    except (ValueError,csv.Error,OSError,zipfile.BadZipFile,RuntimeError) as e: p.error(str(e))
    print(json.dumps(r,sort_keys=True,indent=2))
    return int(a.require_trip and r["trip_count"]==0)

if __name__=="__main__": raise SystemExit(main())
