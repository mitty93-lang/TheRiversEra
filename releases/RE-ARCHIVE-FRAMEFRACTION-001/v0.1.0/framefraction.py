"""Fictional classroom grouping, complete-block fractions and exact unit-rate arithmetic."""
import argparse,hashlib,io,json,re,sys,zipfile
from fractions import Fraction
from pathlib import Path

CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
SCHEMA="rivers.framefraction.lesson.v1"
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
FRAGMENT_SHA="0406fb6db4a19f05ddfe382d41bb4f55f47c183a35a1499531ad64ba3b1d4418"
def source():
    p=Path(__file__).resolve().parent/"upstream"/"frame-fragment.txt";raw=read(p,1024)
    if sha(raw)!=FRAGMENT_SHA or any(line.strip() not in Path(__file__).read_bytes()for line in raw.splitlines()):raise ValueError("exact native arithmetic fragment mismatch")
def full_interval(data,align,rate):
    frames=data//align
    return dict(
                frames=frames,duration_seconds_exact=str(Fraction(frames,rate)),
                )
def evaluate(raw):
    source()
    if len(raw)>65536:raise ValueError("lesson too large")
    o=json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError("nonfinite")))
    fields(o,"schema title cases")
    title=o["title"]
    if o["schema"]!=SCHEMA or type(title) is not str or not 1<=len(title)<=120 or title!=title.strip() or not title.isprintable():raise ValueError("invalid lesson")
    cs=o["cases"]
    if type(cs) is not list or not 1<=len(cs)<=32:raise ValueError("1-32 cases required")
    out=[];seen=set()
    for c in cs:
        fields(c,"id tokens width rate");k,t,w,r=c["id"],c["tokens"],c["width"],c["rate"]
        if not ident(k) or k in seen or type(t) is not int or not 0<=t<=120 or type(w) is not int or not 1<=w<=12 or type(r) is not int or not 1<=r<=20:raise ValueError("unique id, tokens 0-120, width 1-12, rate 1-20")
        seen.add(k);q,rem=divmod(t,w);native=full_interval(t,w,r) if rem==0 else None
        if native is not None and native["frames"]!=q:raise ArithmeticError("native frame disagreement")
        out.append({"id":k,"tokens":t,"width":w,"rate":r,"complete_groups":q,"leftover":rem,"status":"complete" if rem==0 else "incomplete","interval_exact":None if native is None else native["duration_seconds_exact"]})
    return {"schema":"rivers.framefraction.report.v1","title":title,"credit":CREDIT,"source_sha256":sha(raw),"native_fragment_sha256":FRAGMENT_SHA,"cases":out}
def bundle(raw):
    r=evaluate(raw);q=[r["title"],CREDIT,"","Divide each invented token total by its declared group width. Calculate complete groups and leftover tokens. Only for a complete grouping give the exact fraction of a time unit at the supplied abstract rate."]
    a=[r["title"]+" - answer key",CREDIT]
    for row in r["cases"]:
        q.append(row["id"]+": tokens "+str(row["tokens"])+"; width "+str(row["width"])+"; rate "+str(row["rate"])+"; complete groups ____; leftover ____; exact interval if complete ____")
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
        print("FrameFraction:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
