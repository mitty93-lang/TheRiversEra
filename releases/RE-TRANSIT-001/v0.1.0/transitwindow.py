"""Screen exoplanet transit timing envelopes against saved observing blocks."""
import argparse,csv,hashlib,io,json,math,re
from fractions import Fraction as F
from pathlib import Path

KEYS="pl_name pl_orbper pl_orbpererr1 pl_orbpererr2 pl_tranmid pl_tranmiderr1 pl_tranmiderr2 pl_trandur pl_trandurerr1 pl_tsystemref ttv_flag".split()
BLOCKS=["block_id","start_bjd_tdb","end_bjd_tdb"]

def read(p):
    with Path(p).open("rb") as f: raw=f.read(1_000_001)
    if len(raw)>1_000_000: raise ValueError("input exceeds 1 MB")
    return csv.DictReader(io.StringIO(raw.decode("utf-8-sig"),newline=""),strict=True),hashlib.sha256(raw).hexdigest()

def number(s):
    if not re.fullmatch(r"[+-]?(?:[0-9]{1,12}(?:\.[0-9]{1,18})?|\.[0-9]{1,18})(?:[eE][+-]?[0-9]{1,2})?",s):
        raise ValueError("invalid or excessive precision")
    return F(s)

def fmt(x,scale=1_000_000_000):
    # Nearest printed nanoday; all classification uses exact rational arithmetic.
    q=round(x*scale)
    return f"{'-' if q<0 else ''}{abs(q)//scale}.{abs(q)%scale:09d}"

def candidates(planet,a,b,m):
    p,pu,pd,e,eu,ed,d,du=planet
    plo,phi=p+m*pd,p+m*pu
    elo,ehi=e+m*ed,e+m*eu
    h=(d+m*du)/48
    if plo<=0 or 2*h>=plo: raise ValueError("expanded duration overlaps orbital period")
    low=min((a-ehi-h)/plo,(a-ehi-h)/phi)
    high=max((b-elo+h)/plo,(b-elo+h)/phi)
    start,stop=math.ceil(low),math.floor(high)
    if stop-start>10_000: raise ValueError("too many transit candidates; reduce block length")
    for n in range(start,stop+1):
        lo,hi=elo+min(n*plo,n*phi)-h,ehi+max(n*plo,n*phi)+h
        if lo>b or hi<a: continue
        mid=e+n*p
        yield {"cycle":n,"midpoint_bjd_tdb":fmt(mid),"earliest_contact_bjd_tdb":fmt(lo),
            "latest_contact_bjd_tdb":fmt(hi),"envelope_width_minutes":fmt((hi-lo)*1440),
            "status":"full-envelope" if a<=lo and hi<=b else "partial-envelope"}

def run(ephemeris,blocks,m):
    if not F(0)<=m<=5: raise ValueError("uncertainty multiplier must be between zero and five")
    p,ph=read(ephemeris);b,bh=read(blocks)
    if p.fieldnames is None or len(set(p.fieldnames))!=len(p.fieldnames) or not set(KEYS).issubset(p.fieldnames):
        raise ValueError("expected NASA PS columns and unique headers")
    if b.fieldnames!=BLOCKS: raise ValueError("unexpected observing block headers")
    rows=list(p); windows=list(b)
    if not 1<=len(rows)<=100 or not 1<=len(windows)<=100: raise ValueError("provide 1–100 planets and blocks")
    parsed=[]
    seen=set()
    for row in windows:
        if None in row or any(x is None for x in row.values()): raise ValueError("malformed block")
        name=row[BLOCKS[0]]
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}",name) or name in seen: raise ValueError("invalid or duplicate block ID")
        seen.add(name)
        a,e=map(number,(row[BLOCKS[1]],row[BLOCKS[2]]))
        if not 2_000_000<=a<e<=3_000_000 or e-a>F(7): raise ValueError("block must be a full BJD range no longer than seven days")
        parsed.append((name,a,e))
    eligible,excluded=[],[]
    seen=set()
    for row in rows:
        if None in row or any(row[k] is None for k in KEYS): raise ValueError("malformed planet row")
        name=row["pl_name"]
        if not name.strip() or len(name)>120 or not name.isprintable() or name.casefold() in seen: raise ValueError("invalid or duplicate planet")
        seen.add(name.casefold())
        if "".join(c for c in row["pl_tsystemref"].upper() if c.isalnum())!="BJDTDB":
            excluded.append({"planet":name,"reason":"not-explicit-bjd-tdb"})
            continue
        if row["ttv_flag"]!="0":
            excluded.append({"planet":name,"reason":"timing-variation-or-unknown"})
            continue
        try:
            calc=tuple(number(row[k]) for k in KEYS[1:9])
            period,pu,pd,epoch,eu,ed,dur,du=calc
            if not F(1,1000)<=period<=100000 or not 2_000_000<=epoch<=3_000_000 or not (pu>=0>=pd and eu>=0>=ed and dur>0 and du>=0):
                raise ValueError("invalid ephemeris fields")
            if period+m*pd<=0 or (dur+m*du)/24>=period+m*pd:
                raise ValueError("expanded duration overlaps orbital period")
        except ValueError as err:
            excluded.append({"planet":name,"reason":str(err)})
            continue
        eligible.append((name,calc))
    reports=[]
    for name,a,e in sorted(parsed):
        results=[{**r,"planet":n} for n,p in eligible for r in candidates(p,a,e,m)]
        results.sort(key=lambda r:(r["midpoint_bjd_tdb"],r["planet"],r["cycle"]))
        reports.append({"block_id":name,"results":results})
    return {"schema":"transitwindow/1","epoch_scale":"BJD_TDB","excursion_multiplier":str(m),
      "ephemeris_sha256":ph,"blocks_sha256":bh,"eligible_planets":sorted(n for n,_ in eligible),"excluded":sorted(excluded,key=lambda x:x["planet"]),"blocks":reports}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("ephemeris");p.add_argument("blocks");p.add_argument("--uncertainty-multiplier",default="1")
    x=p.parse_args()
    try: r=run(x.ephemeris,x.blocks,number(x.uncertainty_multiplier))
    except (ValueError,csv.Error,OSError) as e: p.error(str(e))
    print(json.dumps(r,sort_keys=True,indent=2))
    return 0 if r["eligible_planets"] else 1

if __name__=="__main__": raise SystemExit(main())
