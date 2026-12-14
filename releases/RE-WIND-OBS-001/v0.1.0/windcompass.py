"""Distinguish scalar, speed-weighted and circular wind means on an audited NOAA grid."""
import argparse,datetime as dt,hashlib,json,math,re
from pathlib import Path

STEP=dt.timedelta(minutes=6)
MAN={"station","units","time_zone","start","end_exclusive","sha256"}

def obj(pairs):
    o={}
    for k,v in pairs:
        if k in o:raise ValueError("duplicate JSON field")
        o[k]=v
    return o

def read(p):
    with Path(p).open("rb") as f:b=f.read(8_000_001)
    if not 1<=len(b)<=8_000_000:raise ValueError("invalid input bytes")
    return json.loads(b,object_pairs_hook=obj),hashlib.sha256(b).hexdigest()

def parse_time(s):
    if not isinstance(s,str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}",s):raise ValueError("invalid UTC timestamp")
    t=dt.datetime.fromisoformat(s)
    if t.minute%6:raise ValueError("timestamp is off six-minute grid")
    return t

def stamp(t):return t.isoformat(timespec="minutes")+"Z"

def v(s,limit):
    if s=="":return None
    if not isinstance(s,str) or not re.fullmatch(r"[0-9]{1,4}(?:\.[0-9]{1,7})?",s):raise ValueError("bad NOAA wind numeric field")
    x=float(s)
    if not 0<=x<=limit:raise ValueError("wind value outside physical-format bounds")
    return x

def out(x):
    r=round(x,6)
    return 0.0 if r==0 else r

def bearing(u,n,scale):
    if scale==0 or math.hypot(u,n)<=1e-10*scale:return None
    a=round(math.degrees(math.atan2(u,n))%360,6)
    return a%360

def summarize(speeds,pairs,calms):
    n0=len(speeds)
    n=len(pairs)
    if not n:
        return {"scalar_mean_speed_m_s":out(math.fsum(speeds)/n0) if n0 else None,
            "resultant_speed_m_s":0.0 if calms else None,"resultant_from_true_deg":None,
            "unit_vector_from_true_deg":None,"direction_coherence":None}
    s=[(v,math.sin(math.radians(a)),math.cos(math.radians(a))) for v,a in pairs]
    e=math.fsum(v*i for v,i,j in s);q=math.fsum(v*j for v,i,j in s)
    ce=math.fsum(i for v,i,j in s);cq=math.fsum(j for v,i,j in s)
    return {"scalar_mean_speed_m_s":out(math.fsum(speeds)/n0),
        "resultant_speed_m_s":out(math.hypot(e,q)/(n+calms)),"resultant_from_true_deg":bearing(e,q,math.fsum(v for v,_,_ in s)),
        "unit_vector_from_true_deg":bearing(ce,cq,n),"direction_coherence":out(math.hypot(ce,cq)/n)}

def audit(wind,manifest,block_minutes):
    a,ad=read(wind);m,md=read(manifest)
    if block_minutes not in {60,180,360,1440}:raise ValueError("block size must be 60, 180, 360 or 1440 minutes")
    if set(m)!=MAN or m["units"]!="metric" or m["time_zone"]!="gmt" or m["sha256"]!=ad:
        raise ValueError("manifest must bind the exact metric GMT input")
    if not isinstance(m["station"],str) or not re.fullmatch(r"[0-9]{7}",m["station"]) or a["metadata"]["id"]!=m["station"]:
        raise ValueError("station identity mismatch")
    start,end=parse_time(m["start"]),parse_time(m["end_exclusive"])
    block=dt.timedelta(minutes=block_minutes)
    samples=block//STEP
    if not dt.timedelta(0)<end-start<=dt.timedelta(days=60) or (end-start)%block:
        raise ValueError("expected fully specified analysis blocks spanning 1 hour–60 days")
    rows={}
    for row in a["data"]:
        t=parse_time(row["t"])
        if not start<=t<end or t in rows:raise ValueError("duplicate or unexpected wind timestamp")
        flag=row["f"]
        if not isinstance(flag,str) or not re.fullmatch(r"[01],[01]",flag):raise ValueError("invalid NOAA wind flags")
        rows[t]=(flag,v(row["s"],100),v(row["d"],360))
    result=[]
    for j in range((end-start)//block):
        a=start+j*block
        speeds=[];pairs=[];calm=0;ex=[]
        for i in range(samples):
            t=a+i*STEP;r=rows.get(t)
            if not r:ex.append([stamp(t),"missing-record"]);continue
            f,s,d=r
            if f!="0,0":ex.append([stamp(t),"flagged-observation"]);continue
            if s is None:ex.append([stamp(t),"missing-speed"]);continue
            speeds.append(s)
            if not s:calm+=1;continue
            if d is None:ex.append([stamp(t),"missing-direction"]);continue
            pairs.append((s,d%360))
        result.append({"start_utc":stamp(a),"end_exclusive_utc":stamp(a+block),"expected_records":samples,
            "scalar_samples":len(speeds),"direction_samples":len(pairs),"calm_samples":calm,"complete":not ex,
            "summary":summarize(speeds,pairs,calm),"exceptions":ex})
    return {"schema":"windcompass/1","station":m["station"],"observation_sha256":ad,"manifest_sha256":md,"blocks":result}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("noaa_wind_json");p.add_argument("manifest");p.add_argument("--block-minutes",type=int,default=360)
    p.add_argument("--require-complete",action="store_true")
    x=p.parse_args()
    try:r=audit(x.noaa_wind_json,x.manifest,x.block_minutes)
    except (ValueError,OSError,TypeError,AttributeError,KeyError) as e:p.error(str(e))
    print(json.dumps(r,sort_keys=True,indent=2))
    return int(x.require_complete and any(not v["complete"] for v in r["blocks"]))

if __name__=="__main__":raise SystemExit(main())
