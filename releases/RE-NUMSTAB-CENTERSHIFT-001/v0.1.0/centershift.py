"""Fictional arithmetic lists: exact shifts and scale transformations of center and spread."""
import argparse,hashlib,io,json,re,sys,zipfile
from fractions import Fraction as F
from pathlib import Path

CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
SCHEMA="rivers.centershift.lesson.v1"
MAX_PACKET=8*1024*1024
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,ensure_ascii=True,indent=2)+"\n").encode()
def pairs(items):
    d={}
    for k,v in items:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def fields(o,keys):
    if type(o) is not dict or set(o)!=set(keys.split()):raise ValueError("unexpected fields")
def ident(v):return type(v) is str and re.fullmatch("[a-z][a-z0-9-]{0,31}",v) is not None
def read(p,limit):
    p=Path(p)
    if p.is_symlink() or not p.is_file():raise ValueError("regular local file required")
    with p.open("rb") as f:b=f.read(limit+1)
    if len(b)>limit:raise ValueError("file too large")
    return b
FRAGMENT_SHA="dfed769854b2998e5c7788f7a0487156c2f06f52cbc538adfbd1a6d1d9899572"
def summarize(x):
    n=len(x);a=sum(x)/n;d=[t-a for t in x]
    moments=sum(t*t for t in d);v=moments/(n-1)
    return {"values":list(map(str,x)),"count":n,"mean":str(a),"centered":list(map(str,d)),"sum_squared_deviations":str(moments),"sample_variance":str(v)}
def source():
    p=Path(__file__).resolve().parent/"upstream"/"center-fragment.txt"
    raw=read(p,1024)
    if sha(raw)!=FRAGMENT_SHA or raw not in Path(__file__).read_bytes():raise ValueError("exact native fragment mismatch")
def value(v,bound):
    if type(v) is int:x=F(v)
    elif type(v) is str and re.fullmatch(r"-?[0-9]{1,2}(?:/[1-9][0-9]?)?",v):x=F(v)
    else:raise ValueError("bounded exact rational required")
    if abs(x)>bound:raise ValueError("value out of bound")
    return x
def evaluate(raw):
    source()
    if len(raw)>65536:raise ValueError("lesson too large")
    o=json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError("nonfinite")))
    fields(o,"schema title cases")
    title=o["title"]
    if o["schema"]!=SCHEMA or type(title) is not str or not 1<=len(title)<=120 or title!=title.strip() or not title.isprintable():raise ValueError("invalid lesson")
    cs=o["cases"]
    if type(cs) is not list or not 1<=len(cs)<=16:raise ValueError("1-16 cases required")
    out=[];seen=set()
    for c in cs:
        fields(c,"id values scale shift");k=c["id"];vs=c["values"]
        if not ident(k) or k in seen or type(vs) is not list or not 2<=len(vs)<=8:raise ValueError("unique case id and 2-8 values")
        seen.add(k);x=[value(v,20) for v in vs];m=value(c["scale"],8);b=value(c["shift"],8)
        a=summarize(x);z=summarize([m*v+b for v in x])
        if F(z["mean"])!=m*F(a["mean"])+b or F(z["sample_variance"])!=m*m*F(a["sample_variance"]) or [F(v) for v in z["centered"]]!=[m*F(v) for v in a["centered"]]:raise ArithmeticError("affine identity mismatch")
        out.append({"id":k,"scale":str(m),"shift":str(b),"before":a,"after":z,"mean_identity":True,"variance_identity":True,"centered_identity":True})
    return {"schema":"rivers.centershift.report.v1","title":title,"credit":CREDIT,"source_sha256":sha(raw),"native_fragment_sha256":FRAGMENT_SHA,"cases":out}
def bundle(raw):
    r=evaluate(raw);o=json.loads(raw);q=[r["title"],CREDIT,"","For each list apply the declared scale and shift to every number. Compute exact means, centered differences, sum of squared deviations and sample variance before/after; check the affine identities."]
    a=[r["title"]+" - answer key",CREDIT]
    for c,row in zip(o["cases"],r["cases"]):
        q.append(c["id"]+": list "+str(c["values"])+"; scale "+str(c["scale"])+"; shift "+str(c["shift"])+"; transformed list ____; mean ____; centered differences ____; sum squares ____; sample variance ____")
        a.append(str(row))
    files={"lesson.json":raw,"report.json":enc(r),"worksheet.txt":("\n".join(q)+"\n").encode(),"answer-key.txt":("\n".join(a)+"\n").encode()}
    files["manifest.json"]=enc({"files":{k:sha(v) for k,v in sorted(files.items())}})
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w") as z:
        for k,v in sorted(files.items()):
            i=zipfile.ZipInfo(k,(2026,12,24,0,0,0));i.create_system=3;i.external_attr=0o100644<<16;z.writestr(i,v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    packet=out.getvalue()
    if len(packet)>MAX_PACKET:raise ValueError("packet exceeds shared 8 MiB bound")
    return packet
def main():
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest="cmd",required=True)
    b=s.add_parser("build");b.add_argument("source");b.add_argument("packet",type=Path)
    v=s.add_parser("verify");v.add_argument("source");v.add_argument("packet",type=Path);v.add_argument("pin")
    a=p.parse_args()
    try:
        packet=bundle(read(a.source,65536))
        if a.cmd=="build":
            if a.packet.suffix.lower()!=".zip":raise ValueError("ZIP output required")
            with a.packet.open("xb") as f:f.write(packet)
            print(sha(packet))
        else:
            existing=read(a.packet,MAX_PACKET)
            if sha(existing)!=a.pin or existing!=packet:raise ValueError("exact replay mismatch")
            print("Verified",a.pin)
        return 0
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError,RecursionError) as e:
        print("CenterShift:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
