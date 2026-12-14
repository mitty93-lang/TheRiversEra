"""Screen new equal-size production measurement subgroups against frozen baseline limits."""
import argparse,csv,hashlib,io,json,re
from fractions import Fraction as F
from pathlib import Path

# NIST Engineering Statistics Handbook 6.3.2.1, published rounded factors.
TABLE=[("1.880","0","3.267"),("1.023","0","2.575"),(".729","0","2.282"),(".577","0","2.115"),
       (".483","0","2.004"),(".419",".076","1.924"),(".373",".136","1.864"),
       (".337",".184","1.816"),(".308",".223","1.777")]

def value(s):
    if not re.fullmatch(r"[+-]?(?:[0-9]{1,12}(?:\.[0-9]{1,9})?|\.[0-9]{1,9})",s):
        raise ValueError("expected bounded decimal measurement")
    return F(s)

def dec(x):
    q=round(x*1000000)
    return f"{'-' if q<0 else ''}{abs(q)//1000000}.{abs(q)%1000000:06d}"

def read(p):
    with Path(p).open("rb") as f:raw=f.read(3_000_001)
    if not 1<=len(raw)<=3_000_000:raise ValueError("invalid input size")
    r=csv.DictReader(io.StringIO(raw.decode("utf-8-sig"),newline=""),strict=True)
    if r.fieldnames!=["phase","group","value"]:raise ValueError("expected phase,group,value CSV header")
    group=[]
    seen=set();seen_review=False
    for x in r:
        if None in x or any(y is None for y in x.values()):raise ValueError("malformed measurement row")
        k=x["group"];ph=x["phase"]
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",k) or ph not in {"baseline","review"}:
            raise ValueError("invalid group ID or phase")
        if ph=="baseline" and seen_review:raise ValueError("baseline groups must precede review data")
        seen_review|=ph=="review"
        if not group or group[-1][0]!=k:
            if k in seen:raise ValueError("group IDs cannot repeat in another block")
            seen.add(k);group.append((k,ph,[]))
        if group[-1][1]!=ph:raise ValueError("group cannot span phases")
        group[-1][2].append(value(x["value"]))
    if not group or len(group)>5000:raise ValueError("expect 1–5000 subgroups")
    return group,hashlib.sha256(raw).hexdigest()

def chart(p):
    group,checksum=read(p)
    size=len(group[0][2])
    if not 2<=size<=10 or any(len(v)!=size for _,_,v in group):
        raise ValueError("equal subgroup sizes of 2–10 are required")
    rows=[(k,ph,sum(vals)/size,max(vals)-min(vals)) for k,ph,vals in group]
    base=[(u,r) for k,ph,u,r in rows if ph=="baseline"]
    reviews=sum(ph=="review" for k,ph,u,r in rows)
    if len(base)<5 or not reviews:raise ValueError("expected at least 5 baseline groups and 1 review group")
    x0=sum(x for x,r in base)/len(base)
    r0=sum(r for x,r in base)/len(base)
    if r0==0:raise ValueError("zero baseline range cannot define usable limits")
    a2,d3,d4=map(F,TABLE[size-2])
    xlo,xhi=x0-a2*r0,x0+a2*r0;rlo,rhi=d3*r0,d4*r0
    out=[]
    for k,ph,u,r in rows:
        f=[]
        if u<xlo:f.append("mean-low")
        if u>xhi:f.append("mean-high")
        if r<rlo:f.append("range-low")
        if r>rhi:f.append("range-high")
        out.append({"group":k,"phase":ph,"mean":dec(u),"range":dec(r),"signals":f})
    bad0=sum(bool(o["signals"]) and o["phase"]=="baseline" for o in out)
    bad1=sum(bool(o["signals"]) and o["phase"]=="review" for o in out)
    return {"schema":"subgroupguard/1","input_sha256":checksum,"subgroup_size":size,"baseline_groups":len(base),"review_groups":reviews,
       "baseline_signal_groups":bad0,"review_signal_groups":bad1,
       "limits":{"mean":{"lower":dec(xlo),"center":dec(x0),"upper":dec(xhi)},"range":{"lower":dec(rlo),"center":dec(r0),"upper":dec(rhi)}},
       "groups":out}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input");p.add_argument("--require-zero-signals",action="store_true")
    a=p.parse_args()
    try:r=chart(a.input)
    except (ValueError,csv.Error,OSError) as e:p.error(str(e))
    print(json.dumps(r,sort_keys=True,indent=2))
    return int(a.require_zero_signals and (r["baseline_signal_groups"]>0 or r["review_signal_groups"]>0))

if __name__=="__main__":raise SystemExit(main())
