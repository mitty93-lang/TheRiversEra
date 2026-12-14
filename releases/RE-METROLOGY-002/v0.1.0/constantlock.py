"""Pin a scientific project's CODATA dependencies and audit a new source vintage."""
import argparse,hashlib,json,re
from decimal import Decimal,localcontext
from pathlib import Path

MARKER="Fundamental Physical Constants --- Complete Listing"
FIELDS={"value","uncertainty","exact_definition","printed_truncated","unit"}

def raw(p):
    with Path(p).open("rb") as f:b=f.read(2_000_001)
    if not 1<=len(b)<=2_000_000:raise ValueError("expected 1–2,000,000 bytes")
    return b,hashlib.sha256(b).hexdigest()

def frac(s):
    q=s.replace(" ","")
    if not re.fullmatch(r"-?[0-9]{1,25}(?:\.[0-9]{1,25})?(?:e[+-]?[0-9]{1,3})?",q):raise ValueError("invalid CODATA number: "+q)
    d=Decimal(q)
    if abs(d.adjusted())>250:raise ValueError("CODATA exponent outside supported range")
    return d

def number(s):
    with localcontext() as c:
        c.prec=80
        return str(frac(s).normalize())

def table(p):
    b,h=raw(p)
    lines=b.decode("ascii").splitlines()
    if not any(MARKER in x for x in lines[:6]):raise ValueError("not a NIST complete listing")
    title=[m.group(1) for x in lines[:8] if (m:=re.fullmatch(r"\s*([0-9]{4}) CODATA adjustment\s*",x))]
    if len(title)!=1:raise ValueError("NIST adjustment vintage not found")
    marker=[i for i,s in enumerate(lines) if re.fullmatch("-{70,}",s.strip())]
    if len(marker)!=1:raise ValueError("NIST fixed-width banner missing or duplicated")
    r={}
    for l in lines[marker[0]+1:]:
        if not l.strip():continue
        p=re.split(r" {2,}",l.strip(),maxsplit=3)
        if len(p) not in {3,4}:raise ValueError("malformed CODATA row")
        name,value,u=p[:3];unit=p[3] if len(p)==4 else ""
        if name in r:raise ValueError("duplicate quantity "+name)
        truncated="..." in value
        if truncated and not re.search(r"\.\.\.(?: e[+-]?[0-9]+)?$",value):raise ValueError("malformed ellipsis")
        exact=u=="(exact)"
        if truncated and not exact:raise ValueError("truncated nonexact value not expected")
        r[name]={"value":number(value.replace("...","")),"uncertainty":None if exact else number(u),
          "exact_definition":exact,"printed_truncated":truncated,"unit":unit}
    if not r:raise ValueError("empty CODATA listing")
    return int(title[0]),h,r

def lock(source,names):
    v,d,t=table(source)
    if len(set(names))!=len(names) or not 1<=len(names)<=250:raise ValueError("select 1–250 distinct quantity names")
    if not set(names)<=t.keys():raise ValueError("unknown quantities: "+", ".join(sorted(set(names)-t.keys())))
    return {"schema":"constantlock/1","codata_year":v,"source_sha256":d,"constants":{n:t[n] for n in sorted(names)}}

def unique(pairs):
    x={}
    for k,v in pairs:
        if k in x:raise ValueError("duplicate JSON field "+k)
        x[k]=v
    return x

def saved(path):
    b,h=raw(path)
    x=json.loads(b,object_pairs_hook=unique)
    if not isinstance(x,dict) or set(x)!={"schema","codata_year","source_sha256","constants"} or x["schema"]!="constantlock/1":
        raise ValueError("wrong lock schema")
    if type(x["codata_year"]) is not int or not 1800<=x["codata_year"]<=3000 or not re.fullmatch(r"[0-9a-f]{64}",x["source_sha256"]):
        raise ValueError("invalid lock provenance")
    if not isinstance(x["constants"],dict) or not 1<=len(x["constants"])<=250:raise ValueError("invalid lock quantity count")
    for name,r in x["constants"].items():
        if not name or not isinstance(r,dict) or set(r)!=FIELDS or any(type(r[k]) is not bool for k in ("exact_definition","printed_truncated")) or not isinstance(r["unit"],str):
            raise ValueError("invalid locked decimal or quantity")
        if r["printed_truncated"] and not r["exact_definition"]:raise ValueError("invalid lock ellipsis status")
        if r["exact_definition"]!=(r["uncertainty"] is None):raise ValueError("invalid lock uncertainty state")
        frac(r["value"].lower())
        if r["uncertainty"] is not None:frac(r["uncertainty"].lower())
    return x,h

def review(lock_path,source):
    l,h=saved(lock_path)
    y,d,t=table(source)
    rows=[]
    for name,a in sorted(l["constants"].items()):
        b=t.get(name)
        if b is None:
            rows.append({"quantity":name,"status":"missing-quantity","locked":a})
            continue
        changed=sorted(k for k in FIELDS if a[k]!=b[k])
        with localcontext() as c:
            c.prec=80
            delta=str((Decimal(b["value"])-Decimal(a["value"])).normalize()) if "value" in changed and a["unit"]==b["unit"] and not (a["printed_truncated"] or b["printed_truncated"]) else None
        rows.append({"quantity":name,"status":"changed" if changed else "match","changed_fields":changed,
                     "printed_value_delta":delta,"locked":a,"candidate":b})
    return {"schema":"constantlock-audit/1","locked_year":l["codata_year"],"candidate_year":y,
        "candidate_sha256":d,"lock_sha256":h,"whole_source_matches":l["source_sha256"]==d,
        "review_count":sum(r["status"]!="match" for r in rows),"quantities":rows}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="action",required=True)
    mk=sub.add_parser("lock");mk.add_argument("source");mk.add_argument("quantity",nargs="+")
    check=sub.add_parser("audit");check.add_argument("lock_file");check.add_argument("source")
    check.add_argument("--require-pins",action="store_true")
    check.add_argument("--require-source",action="store_true")
    a=p.parse_args()
    try:out=lock(a.source,a.quantity) if a.action=="lock" else review(a.lock_file,a.source)
    except (ValueError,KeyError,TypeError,AttributeError,OSError) as e:p.error(str(e))
    print(json.dumps(out,sort_keys=True,indent=2))
    return int(a.action=="audit" and ((a.require_pins and out["review_count"]>0) or (a.require_source and not out["whole_source_matches"])))

if __name__=="__main__":raise SystemExit(main())
