"""Audit historical tide prediction residuals from two saved NOAA CO-OPS exports."""
import argparse,datetime as dt,hashlib,json,re,statistics
from fractions import Fraction as F
from pathlib import Path

STEP=dt.timedelta(minutes=6)
EPOCH=dt.datetime(1970,1,1)
HEADERS={"station","datum","units","time_zone","start","end_exclusive","observation_sha256","prediction_sha256"}

def object_keys(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate JSON key: "+k)
        d[k]=v
    return d

def source(p):
    with Path(p).open("rb") as f: raw=f.read(8_000_001)
    if len(raw)>8_000_000:raise ValueError("input file exceeds 8 MB")
    d=json.loads(raw,object_pairs_hook=object_keys)
    if not isinstance(d,dict) or "error" in d:raise ValueError("not a successful NOAA data object")
    return d,hashlib.sha256(raw).hexdigest()

def parsed(s):
    if not isinstance(s,str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}",s):
        raise ValueError("timestamp must be YYYY-MM-DD HH:MM UTC")
    t=dt.datetime.fromisoformat(s)
    if (t-EPOCH)%STEP:raise ValueError("timestamp off six-minute grid")
    return t

def fmt(t):return t.isoformat(timespec="minutes")+"Z"

def metric(s):
    if not isinstance(s,str) or not re.fullmatch(r"[+-]?[0-9]{1,5}(?:\.[0-9]{1,8})?",s):raise ValueError("unexpected decimal water level")
    x=F(s)
    if not -100<=x<=100:raise ValueError("water level out of supported range")
    return x

def dec(x):
    if x is None:return None
    q=round(x*1000000)
    return f"{'-' if q<0 else ''}{abs(q)//1000000}.{abs(q)%1000000:06d}"

def indexed(d,k,start,end):
    a=d[k]
    if not isinstance(a,list):raise ValueError("expected NOAA records")
    r={}
    for row in a:
        t=parsed(row["t"])
        if t in r or not start<=t<end:raise ValueError("duplicate or out-of-window timestamp in "+k)
        r[t]=row
    return r

def audit(observed,predicted,manifest,threshold,allow_preliminary):
    meta,mh=source(manifest)
    a,ah=source(observed)
    b,bh=source(predicted)
    if set(meta)!=HEADERS or not isinstance(meta["station"],str) or not re.fullmatch(r"[0-9]{7}",meta["station"]):
        raise ValueError("invalid analysis manifest")
    if meta["units"]!="metric" or meta["time_zone"]!="gmt" or not re.fullmatch(r"[A-Z][A-Z0-9_]{1,15}",meta["datum"]):
        raise ValueError("declare metric units, GMT and explicit common datum")
    if a["metadata"]["id"]!=meta["station"] or ah!=meta["observation_sha256"] or bh!=meta["prediction_sha256"]:
        raise ValueError("station or declared input SHA-256 mismatch")
    s,e=parsed(meta["start"]),parsed(meta["end_exclusive"])
    n=(e-s)//STEP
    if not 1<=n<=14880 or not 0<=threshold<=10:raise ValueError("use a 6-minute to 62-day range and 0–10 m threshold")
    obs,pred=indexed(a,"data",s,e),indexed(b,"predictions",s,e)
    vals=[]; exe=[];runs=[];run=[]; prelim=0; verified=0
    def save(r):
        if r:
            runs.append({"start_utc":fmt(r[0][0]),"end_utc":fmt(r[-1][0]),"observations":len(r),"elapsed_minutes":6*(len(r)-1),
                "max_residual_m":dec(max(v for _,v in r))})
    for i in range(n):
        t=s+i*STEP
        o,p=obs.get(t),pred.get(t)
        causes=[]
        if o is None:causes.append("missing-observation")
        if p is None:causes.append("missing-prediction")
        if o is not None:
            q=o["q"];flags=o["f"].split(",")
            if q not in {"p","v"} or len(flags)!=4 or not re.fullmatch(r"[0-9]{1,3}",flags[0]) or any(x not in {"0","1"} for x in flags[1:]) or (q=="v" and flags[0] not in {"0","1"}):
                raise ValueError("unknown NOAA quality/flag format")
            if q=="p" and not allow_preliminary:causes.append("preliminary-not-enabled")
            if q=="v" and flags[0]=="1":causes.append("inferred-observation")
            if "1" in flags[1:]:causes.append("noaa-tolerance-flag")
        if (o is not None and not o["v"]) or (p is not None and not p["v"]):causes.append("missing-level-value")
        if causes:
            exe.append({"utc":fmt(t),"reasons":causes});save(run);run=[]
            continue
        r=metric(o["v"])-metric(p["v"])
        vals.append((t,r))
        if o["q"]=="p":prelim+=1
        else:verified+=1
        if r>=threshold:run.append((t,r))
        else:save(run);run=[]
    save(run)
    residuals=[v for _,v in vals]
    return {"schema":"tidetrace/1","station":meta["station"],"datum":meta["datum"],"units":"meters",
       "manifest_sha256":mh,"observation_sha256":ah,"prediction_sha256":bh,"allow_preliminary":allow_preliminary,
       "expected_points":n,"accepted_pairs":len(vals),"preliminary_pairs":prelim,"verified_pairs":verified,
       "complete":len(vals)==n,"threshold_m":dec(threshold),"mean_residual_m":dec(statistics.mean(residuals) if vals else None),
       "median_residual_m":dec(statistics.median(residuals) if vals else None),
       "max_residual_m":dec(max(residuals) if vals else None),"max_utc":fmt(max(vals,key=lambda r:r[1])[0]) if vals else None,
       "above_threshold_runs":runs,"exceptions":exe}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("observed");p.add_argument("predicted");p.add_argument("manifest")
    p.add_argument("--threshold-m",default="0.40");p.add_argument("--allow-preliminary",action="store_true")
    p.add_argument("--require-complete",action="store_true")
    x=p.parse_args()
    try:r=audit(x.observed,x.predicted,x.manifest,metric(x.threshold_m),x.allow_preliminary)
    except (ValueError,KeyError,TypeError,AttributeError,OSError) as e:p.error(str(e))
    print(json.dumps(r,sort_keys=True,indent=2))
    return int(x.require_complete and not r["complete"])

if __name__=="__main__":raise SystemExit(main())
