"""Teach ACS rental share with 90% margin-of-error and explicit input quality."""
import argparse,csv,hashlib,io,json,re
from decimal import Decimal as D,localcontext
from pathlib import Path

HEADER=["GEO_ID","B25003_E001","B25003_M001","B25003_E002","B25003_M002","B25003_E003","B25003_M003"]
FIELDS=("B25003_E001","B25003_M001","B25003_E003","B25003_M003")
NONNUM={"","-","(X)","**","***","*****","N","null"}
PAT=r"\d{7}US[A-Z0-9]{0,20}"

def count(s):
    if s in NONNUM:return None
    if not re.fullmatch(r"-?[0-9]{1,11}",s):raise ValueError("unexpected ACS count syntax")
    v=int(s)
    return None if v<0 else v

def fmt(x):
    return format(x.quantize(D(".000001")),"f")

def share(n,d,nmoe,dmoe):
    if not 0<=n<=d or d==0 or min(nmoe,dmoe)<0:raise ValueError("invalid numerator, denominator or MOE")
    with localcontext() as ctx:
        ctx.prec=54
        p=D(n)/D(d)
        minus=D(nmoe)**2-(p*D(dmoe))**2
        fallback=minus<0
        variance=D(nmoe)**2+(p*D(dmoe))**2 if fallback else minus
        m=100*variance.sqrt()/D(d)
        pe=100*p
        return {"renter_share_pct":fmt(pe),"moe_90_pp":fmt(m),"lower_unclipped_pct":fmt(pe-m),
          "upper_unclipped_pct":fmt(pe+m),"display_lower_pct":fmt(max(D(0),pe-m)),
          "display_upper_pct":fmt(min(D(100),pe+m)),
          "moe_method":"ratio-fallback" if fallback else "subset-proportion"}

def audit(path,prefix):
    if prefix is not None and not re.fullmatch(r"[A-Z0-9]{1,25}",prefix):raise ValueError("invalid GEO_ID prefix")
    with Path(path).open("rb") as f:raw=f.read(32_000_001)
    if not 1<=len(raw)<=32_000_000:raise ValueError("input exceeds 32 MB or empty")
    r=csv.DictReader(io.StringIO(raw.decode("utf-8-sig"),newline=""),delimiter="|",strict=True)
    if r.fieldnames!=HEADER:raise ValueError("expected Census Summary File B25003 standard columns")
    seen=set();out=[]
    for x in r:
        if None in x or any(v is None for v in x.values()):raise ValueError("malformed tabular row")
        key=x["GEO_ID"]
        if prefix is not None and not key.startswith(prefix):continue
        if not re.fullmatch(PAT,key) or key in seen:raise ValueError("invalid or duplicate GEO_ID")
        seen.add(key)
        d,dm,n,nm=[count(x[k]) for k in FIELDS]
        rec={"geo_id":key,"occupied_estimate":d,"occupied_moe_90":dm,"renter_estimate":n,"renter_moe_90":nm}
        if None in (d,dm,n,nm):
            rec["status"]="suppressed-or-unavailable"
        elif not 0<=n<=d or d==0:
            rec["status"]="invalid-denominator-or-subset"
        else:
            rec.update(share(n,d,nm,dm),status="estimated")
        out.append(rec)
    if not out:raise ValueError("no matching ACS records")
    return {"schema":"tenurelens/1","source_sha256":hashlib.sha256(raw).hexdigest(),"table":"B25003",
      "geo_prefix":prefix,"row_count":len(out),"estimated_rows":sum(x["status"]=="estimated" for x in out),
      "ratio_fallback_rows":sum(x.get("moe_method")=="ratio-fallback" for x in out),"rows":sorted(out,key=lambda r:r["geo_id"])}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("summary_dat");p.add_argument("--geo-prefix");p.add_argument("--require-all",action="store_true")
    a=p.parse_args()
    try:out=audit(a.summary_dat,a.geo_prefix)
    except (ValueError,OSError,csv.Error) as e:p.error(str(e))
    print(json.dumps(out,sort_keys=True,indent=2))
    return int(a.require_all and out["estimated_rows"]!=out["row_count"])

if __name__=="__main__":raise SystemExit(main())
