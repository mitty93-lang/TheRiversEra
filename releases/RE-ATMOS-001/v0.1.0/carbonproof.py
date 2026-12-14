"""Reconcile NOAA's monthly Mauna Loa observations and annual CO2 growth release."""
import argparse,csv,hashlib,io,json,re
from fractions import Fraction as F
from pathlib import Path

MONTH=["year","month","decimal date","average","deseasonalized","ndays","sdev","unc"]
GROWTH=["year","ann inc","unc"]
PRE_NOAA=(1974,5)
RELOCATION_START=(2022,12)
RELOCATION_END=(2023,7)

def read(path,headers):
    with Path(path).open("rb") as f: raw=f.read(4_000_001)
    if len(raw)>4_000_000: raise ValueError("archive field file exceeds 4 MB")
    s=raw.decode("utf-8-sig").splitlines()
    r=csv.DictReader(io.StringIO("\n".join(x for x in s if x.strip() and not x.startswith("#")),newline=""),strict=True)
    if r.fieldnames!=headers: raise ValueError("unexpected NOAA columns")
    rows=list(r)
    if any(None in x or any(v is None for v in x.values()) for x in rows): raise ValueError("malformed NOAA CSV row")
    return rows,hashlib.sha256(raw).hexdigest()

def whole(s,lo,hi):
    if not re.fullmatch(r"-?[0-9]{1,5}",s) or not lo<=int(s)<=hi: raise ValueError("integer field out of range")
    return int(s)

def val(s,lo,hi):
    if not re.fullmatch(r"-?[0-9]{1,6}(?:\.[0-9]{1,8})?",s): raise ValueError("decimal field unsupported")
    f=F(s)
    if not lo<=f<=hi: raise ValueError("decimal field out of range")
    return f

def fixed(x):
    q=round(x*10000)
    return f"{'-' if q<0 else ''}{abs(q)//10000}.{abs(q)%10000:04d}"

def load_month(path):
    items,digest=read(path,MONTH)
    r={}
    for x in items:
        k=(whole(x["year"],1800,3000),whole(x["month"],1,12))
        if k in r: raise ValueError("duplicate month")
        n=whole(x["ndays"],-1,31)
        sd=val(x["sdev"],-10,200)
        unc=val(x["unc"],-10,200)
        adjusted=val(x["deseasonalized"],-100,10000)
        mean=val(x["average"],-100,10000)
        quality="historical-coverage-unspecified" if k<PRE_NOAA else "interpolated-or-no-valid-coverage" if (n<=0 or sd<0 or unc<0) else "observed"
        if min(adjusted,mean)<=0:quality="missing-value"
        r[k]=(adjusted,quality)
    return r,digest

def load_annual(path):
    items,digest=read(path,GROWTH);r={}
    for x in items:
        k=whole(x["year"],1800,3000)
        if k in r: raise ValueError("duplicate annual result")
        r[k]=(val(x["ann inc"],-100,100),val(x["unc"],0,100))
    return r,digest

def centered(y):
    return [(y-1,11),(y-1,12),(y,1),(y,2)]

def reconcile(months_path,annual_path,first,last,tol=F(15,1000),observed_only=False):
    if not 1801<=first<=last<=2998 or last-first>150 or not 0<=tol<=F(1,2):
        raise ValueError("invalid audit range or tolerance")
    months,md=load_month(months_path)
    annual,ad=load_annual(annual_path)
    out=[]
    for y in range(first,last+1):
        begin,finish=centered(y),centered(y+1)
        ids=begin+finish
        records=[]
        for d in ids:
            x,v=months.get(d,(None,"missing-month"))
            label=f"{d[0]:04d}-{d[1]:02d}"
            records.append({"month":label,"deseasonalized_ppm":fixed(x) if x is not None and x>0 else None,
                "coverage":v,"relocation_period":RELOCATION_START<=d<=RELOCATION_END})
        year_result=annual.get(y)
        rejected=any(months.get(k,(None,))[0] is None or months[k][0]<=0 for k in ids)
        rejected|=observed_only and any(months[k][1]!="observed" for k in ids if k in months)
        delta=None if rejected else (sum(months[k][0] for k in finish)-sum(months[k][0] for k in begin))/4
        diff=None if delta is None or year_result is None else delta-year_result[0]
        out.append({"year":y,"status":"incomplete-month-window" if delta is None else "unpublished-year" if year_result is None else "match" if abs(diff)<=tol else "difference",
            "reconstructed_ppm_per_year":None if delta is None else fixed(delta),"published_ppm_per_year":None if year_result is None else fixed(year_result[0]),
            "published_uncertainty_ppm_per_year":None if year_result is None else fixed(year_result[1]),
            "difference_ppm_per_year":None if diff is None else fixed(diff),"window_months":records})
    return {"schema":"carbonproof/1","series":"NOAA Mauna Loa published record","monthly_sha256":md,"annual_sha256":ad,
       "rounding_tolerance_ppm_per_year":str(tol),"observed_only":observed_only,
       "status_counts":{v:sum(r["status"]==v for r in out) for v in ("match","difference","unpublished-year","incomplete-month-window")},"years":out}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("monthly");p.add_argument("annual");p.add_argument("first",type=int);p.add_argument("last",type=int)
    p.add_argument("--observed-only",action="store_true");p.add_argument("--require-match",action="store_true")
    a=p.parse_args()
    try: r=reconcile(a.monthly,a.annual,a.first,a.last,observed_only=a.observed_only)
    except (ValueError,csv.Error,OSError) as e: p.error(str(e))
    print(json.dumps(r,sort_keys=True,indent=2))
    return int(a.require_match and r["status_counts"]["match"]!=len(r["years"]))

if __name__=="__main__": raise SystemExit(main())
