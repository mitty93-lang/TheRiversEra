"""Compare EPA liquid-fuel label values by trip distance without arithmetic-MPG errors."""
import argparse,csv,hashlib,io,json,re
from fractions import Fraction as F
from pathlib import Path

HEAD=["id","label","fuel","city_us_mpg","highway_us_mpg","published_combined_us_mpg"]
GALLON_L=F("3.785411784")
MILE_KM=F("1.609344")
LABEL_CITY=F(".55")

def n(s):
    if not re.fullmatch(r"[0-9]{1,8}(?:\.[0-9]{1,8})?",s):raise ValueError("expected nonnegative bounded decimal")
    return F(s)

def fmt(x):
    z=round(x*1_000_000)
    return f"{'-' if z<0 else ''}{abs(z)//1_000_000}.{abs(z)%1_000_000:06d}"

def mixed(c,h,f):
    return 1/(f/c+(1-f)/h)

def scenario(c,h,f,m):
    if not (1<=c<=200 and 1<=h<=200 and 0<=f<=1 and 0<m<=100_000_000):
        raise ValueError("require MPG 1–200, city fraction zero to one, positive possible miles")
    cg=m*f/c;hg=m*(1-f)/h;total=cg+hg
    return {"mixed_us_mpg":fmt(m/total),"arithmetic_mpg_not_valid":fmt(f*c+(1-f)*h),
        "city_us_gallons":fmt(cg),"highway_us_gallons":fmt(hg),"total_us_gallons":fmt(total),
        "litres_per_100_km":fmt(100*total*GALLON_L/(m*MILE_KM))}

def label_review(c,h,k):
    lower=mixed(c-F(".5"),h-F(".5"),LABEL_CITY)
    upper=mixed(c+F(".5"),h+F(".5"),LABEL_CITY)
    return {"epa_city_fraction":"0.55","mixed_using_printed_inputs_us_mpg":fmt(mixed(c,h,LABEL_CITY)),
       "possible_mix_given_integer_label_rounding_us_mpg":[fmt(lower),fmt(upper)],
       "published_combined_us_mpg":str(k),"consistent_with_rounding":max(lower,k-F(".5"))<=min(upper,k+F(".5"))}

def run(p,f,m):
    if not 0<=f<=1 or not 0<m<=100_000_000:raise ValueError("invalid scenario")
    with Path(p).open("rb") as h:raw=h.read(2_000_001)
    if not 1<=len(raw)<=2_000_000:raise ValueError("empty or oversized label file")
    c=csv.DictReader(io.StringIO(raw.decode("utf-8-sig"),newline=""),strict=True)
    if c.fieldnames!=HEAD:raise ValueError("wrong vehicle schema")
    ids=set();out=[]
    for r in c:
        if None in r or any(v is None for v in r.values()):raise ValueError("malformed label row")
        key=r["id"]
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",key) or key in ids:raise ValueError("invalid or duplicate configuration ID")
        ids.add(key)
        if len(ids)>5000 or not 1<=len(r["label"])<=200 or not r["label"].isprintable():raise ValueError("invalid label or record count")
        if r["fuel"] not in {"gasoline","diesel"}:raise ValueError("only single-fuel gasoline or diesel MPG; no MPGe or flex-fuel labels")
        g,h,k=[n(r[x]) for x in HEAD[3:]]
        if any(x.denominator!=1 or not 1<=x<=200 for x in (g,h,k)):raise ValueError("expected rounded integer US MPG label ratings")
        out.append({"id":key,"label":r["label"],"fuel":r["fuel"],"city_us_mpg":str(g),"highway_us_mpg":str(h),
            "scenario":scenario(g,h,f,m),"published_label_check":label_review(g,h,k)})
    if not out:raise ValueError("no vehicle configurations")
    return {"schema":"mixmileage/1","source_sha256":hashlib.sha256(raw).hexdigest(),"distance_miles":fmt(m),
       "city_distance_fraction":fmt(f),"record_count":len(out),
       "label_review_count":sum(not v["published_label_check"]["consistent_with_rounding"] for v in out),"vehicles":out}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("labels");p.add_argument("--city-fraction",default=".55");p.add_argument("--miles",default="100")
    p.add_argument("--require-label-consistency",action="store_true")
    a=p.parse_args()
    try:r=run(a.labels,n("0"+a.city_fraction if a.city_fraction.startswith(".") else a.city_fraction),n(a.miles))
    except (ValueError,OSError,csv.Error) as e:p.error(str(e))
    print(json.dumps(r,sort_keys=True,indent=2))
    return int(a.require_label_consistency and r["label_review_count"]>0)

if __name__=="__main__":raise SystemExit(main())
