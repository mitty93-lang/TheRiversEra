"""Exact abstract classroom polynomial algebra, not an engineering tool."""
from fractions import Fraction as F
from math import comb
from pathlib import Path
import argparse,base64,hashlib,json,sys,re
from upstream.curve import split
ROOT=Path(__file__).resolve().parent
SCHEMA="athos.polyalgebra.classroom.v1"
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(v):return (json.dumps(v,sort_keys=True,indent=2,ensure_ascii=True)+"\n").encode()
def unique(pairs):
    out={}
    for k,v in pairs:
        if k in out:raise ValueError("duplicate field")
        out[k]=v
    return out
def object_keys(obj,keys):
    if type(obj) is not dict or set(obj)!=set(keys):raise ValueError("unexpected or missing fields")
def rational(v):
    if type(v) is int:v=str(v)
    if type(v) is not str or not re.fullmatch(r"-?[0-9]{1,3}(?:/[1-9][0-9]{0,2})?",v):raise ValueError("bounded integer or rational string required")
    x=F(v)
    if abs(x)>20 or x.denominator>100:raise ValueError("coefficient out of range")
    return x
def coeffs(v):
    if type(v) is not list or not 1<=len(v)<=5:raise ValueError("expected 1–5 coefficients")
    return [rational(x) for x in v]
def lift(a,d):
    n=len(a)-1
    if d<n:raise ValueError("degree reduction not supported")
    return [sum((a[i]*F(comb(n,i)*comb(d-n,k-i),comb(d,k)) for i in range(max(0,k-d+n),min(n,k)+1)),F(0)) for k in range(d+1)]
def mul(a,b):
    n,m=len(a)-1,len(b)-1
    return [sum((a[i]*b[k-i]*F(comb(n,i)*comb(m,k-i),comb(n+m,k)) for i in range(max(0,k-m),min(n,k)+1)),F(0)) for k in range(n+m+1)]
def value(a,t):
    n=len(a)-1
    return sum((x*comb(n,i)*t**i*(1-t)**(n-i) for i,x in enumerate(a)),F(0))
def partition(a,cuts):
    pieces=[];remain=[(v,) for v in a];lo=F(0)
    for hi in cuts+[F(1)]:
        left,remain=split(remain,(hi-lo)/(1-lo))
        p=[v[0] for v in left]
        area=(hi-lo)*sum(p,F(0))/len(p)
        pieces.append({"interval":[str(lo),str(hi)],"controls":[str(v) for v in p],"integral":str(area),"midpoint_value":str(value(p,F(1,2)))})
        lo=hi
    return pieces
def analyze(raw):
    if len(raw)>32768:raise ValueError("source exceeds 32 KiB")
    obj=json.loads(raw.decode("utf-8"),object_pairs_hook=unique,parse_constant=lambda x: (_ for _ in ()).throw(ValueError("invalid number")))
    object_keys(obj,("schema","cases"))
    if obj["schema"]!=SCHEMA or type(obj["cases"]) is not list or not 1<=len(obj["cases"])<=12:raise ValueError("invalid worksheet schema")
    reports=[];ids=set()
    for case in obj["cases"]:
        object_keys(case,("id","left","right","cuts"))
        ident=case["id"]
        if type(ident) is not str or not re.fullmatch("case-[a-z][a-z0-9-]{0,29}",ident) or ident in ids:raise ValueError("invalid or duplicate case id")
        ids.add(ident);a,b=coeffs(case["left"]),coeffs(case["right"])
        if type(case["cuts"]) is not list or len(case["cuts"])>5:raise ValueError("0–5 cuts required")
        cuts=[rational(x) for x in case["cuts"]]
        if cuts!=sorted(set(cuts)) or any(not 0<x<1 for x in cuts):raise ValueError("cuts must strictly increase inside (0,1)")
        d=max(len(a),len(b))-1;aa,bb=lift(a,d),lift(b,d)
        diff=[x-y for x,y in zip(aa,bb)];add=[x+y for x,y in zip(aa,bb)]
        row={"id":ident,"left_elevated":list(map(str,aa)),"right_elevated":list(map(str,bb)),"equal_polynomial":not any(diff),"operations":{}}
        for name,p in (("sum",add),("difference",diff),("product",mul(a,b))):
            parts=partition(p,cuts);total=sum(p,F(0))/len(p)
            if sum((F(r["integral"]) for r in parts),F(0))!=total:raise ValueError("partition identity failure")
            row["operations"][name]={"coefficients":list(map(str,p)),"integral":str(total),"pieces":parts}
        reports.append(row)
    return {"schema":"athos.polyalgebra.report.v1","source_sha256":sha(raw),"source_base64":base64.b64encode(raw).decode(),"engine_sha256":sha(Path(__file__).read_bytes()),"curve_sha256":sha((ROOT/"upstream/curve.py").read_bytes()),"cases":reports,"credit":"Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"}
def read(path,limit=2**20):
    p=Path(path)
    if p.is_symlink() or not p.is_file():raise ValueError("regular local file required")
    with p.open("rb") as f:raw=f.read(limit+1)
    if len(raw)>limit:raise ValueError("file exceeds size limit")
    return raw
def main():
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest="cmd",required=True)
    x=s.add_parser("study");x.add_argument("source");x.add_argument("report")
    for n in ("show","verify"):
        x=s.add_parser(n);x.add_argument("report");x.add_argument("pin")
    a=p.parse_args()
    try:
        if a.cmd=="study":
            out=canonical(analyze(read(a.source,32768)))
            with Path(a.report).open("xb") as f:f.write(out)
            print(sha(out));return 0
        raw=read(a.report)
        if sha(raw)!=a.pin:raise ValueError("report pin mismatch")
        stored=json.loads(raw.decode("utf-8"),object_pairs_hook=unique)
        source=base64.b64decode(stored["source_base64"],validate=True)
        if raw!=canonical(analyze(source)):raise ValueError("report replay mismatch")
        if a.cmd=="show":print(raw.decode(),end="")
        else:print("Verified",a.pin)
        return 0
    except (ValueError,OSError,KeyError,TypeError,RecursionError,ZeroDivisionError) as e:
        print("Worksheet error:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
