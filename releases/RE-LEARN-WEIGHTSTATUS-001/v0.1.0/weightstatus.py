"""Fictional classroom weighted number-card arithmetic under two explicit blank conventions."""
import argparse,hashlib,io,json,re,sys,zipfile
from fractions import Fraction as F
from pathlib import Path
from upstream.weighted_arithmetic import Item,weighted
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
SCHEMA="rivers.weightstatus.lesson.v1"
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
def value(v):
    if type(v) is int:return F(v)
    if type(v) is str and re.fullmatch(r"[0-9]{1,2}(?:/[1-9][0-9]?)?",v):return F(v)
    raise ValueError("bounded nonnegative rational number required")
def evaluate(raw):
    if len(raw)>65536:raise ValueError("lesson too large")
    o=json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError("nonfinite")))
    fields(o,"schema title groups")
    title=o["title"]
    if o["schema"]!=SCHEMA or type(title) is not str or not 1<=len(title)<=120 or title!=title.strip() or not title.isprintable():raise ValueError("invalid lesson")
    gs=o["groups"]
    if type(gs) is not list or not 1<=len(gs)<=8:raise ValueError("1-8 groups required")
    seen=set();groups=[]
    status={"filled":"graded","zero":"missing","blank":"ungraded","omit":"excused"}
    for g in gs:
        fields(g,"id weight cards");k,w,cs=g["id"],g["weight"],g["cards"]
        if not ident(k) or k in seen or type(w) is not int or not 0<=w<=100 or type(cs) is not list or len(cs)>12:raise ValueError("unique group id, integer weight 0-100, up to 12 cards")
        seen.add(k);items=[]
        for i,c in enumerate(cs):
            if type(c) is not dict or set(c) not in ({"state","capacity"},{"state","capacity","value"}):raise ValueError("card fields")
            s=c["state"]
            if type(s) is not str or s not in status or (s=="filled")!=("value" in c):raise ValueError("only filled cards declare value")
            maximum=value(c["capacity"]);points=value(c["value"]) if s=="filled" else F(0)
            if not 0<maximum<=50 or not 0<=points<=maximum:raise ValueError("capacity >0 <=50; value within capacity")
            items.append(Item(k+"-"+str(i),status[s],maximum,points))
        groups.append((k,F(w),items))
    if sum(g[1] for g in groups)!=100:raise ValueError("weights must sum to exactly 100")
    modes=[]
    for mode,zero in (("blank-omitted",False),("blank-as-zero",True)):
        total,rows=weighted(groups,zero)
        modes.append({"convention":mode,"total_percent":None if total is None else str(total),"groups":rows})
    return {"schema":"rivers.weightstatus.report.v1","title":title,"credit":CREDIT,"source_sha256":sha(raw),"conventions":modes}
def bundle(raw):
    r=evaluate(raw);o=json.loads(raw);q=[r["title"],CREDIT,"","For each invented group compute its included denominator and earned sum. Compare blank-omitted and blank-as-zero conventions. Omit is excluded in both, zero is included in both."]
    a=[r["title"]+" - answer key",CREDIT]
    for g in o["groups"]:
        q.append(g["id"]+": configured weight "+str(g["weight"])+"; cards "+str(g["cards"])+"; denominator ____; numerator ____; adjusted weight ____; contribution ____")
    q.append("Total normalized percentage, blank omitted ____; blank counted as zero ____")
    for v in r["conventions"]:
        a.append(v["convention"]+": total percentage "+str(v["total_percent"]))
        for row in v["groups"]:a.append(str(row))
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
        print("WeightStatus:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
