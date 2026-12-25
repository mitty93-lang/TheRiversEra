"""Abstract classroom unordered integer partitions classified by number of parts."""
import argparse,hashlib,io,json,re,sys,zipfile
from fractions import Fraction as F
from pathlib import Path
from upstream.partitionwitness import audit
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
SCHEMA="athos.partlength.lesson.v1"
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
def profile(total,parts,distinct):
    w=[[0]*(total+1) for _ in range(total+1)]
    w[0][0]=1
    for v in sorted(parts):
        for t in (range(total,v-1,-1) if distinct else range(v,total+1)):
            for k in range(1,total+1):w[t][k]+=w[t-v][k-1]
    counts=w[total]
    native=audit({"total":total,"parts":parts,"distinct":distinct})["count"]
    if sum(counts)!=native:raise ArithmeticError("length counts differ from native total")
    lengths=[i for i,c in enumerate(counts) if c]
    return {"mode":"distinct" if distinct else "repeated","counts_by_length":counts,"count":native,"nonzero_lengths":[lengths[0],lengths[-1]] if lengths else []}
def evaluate(raw):
    if len(raw)>65536:raise ValueError("lesson too large")
    o=json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError("nonfinite")))
    fields(o,"schema title cases")
    title=o["title"]
    if o["schema"]!=SCHEMA or type(title) is not str or not 1<=len(title)<=120 or title!=title.strip() or not title.isprintable():raise ValueError("invalid lesson")
    if type(o["cases"]) is not list or not 1<=len(o["cases"])<=32:raise ValueError("1-32 cases required")
    rows=[];seen=set()
    for c in o["cases"]:
        fields(c,"id total parts")
        k,t,p=c["id"],c["total"],c["parts"]
        if not ident(k) or k in seen or type(t) is not int or not 0<=t<=40 or type(p) is not list or not 1<=len(p)<=8 or any(type(v) is not int or not 1<=v<=40 for v in p) or len(p)!=len(set(p)):raise ValueError("unique case id, total 0-40 and 1-8 distinct positive sizes 1-40 required")
        seen.add(k)
        rows.append({"id":k,"total":t,"parts":sorted(p),"modes":[profile(t,p,d) for d in (False,True)]})
    return {"schema":"athos.partlength.report.v1","title":title,"credit":CREDIT,"source_sha256":sha(raw),"cases":rows}
def bundle(raw):
    r=evaluate(raw);q=[r["title"],CREDIT,"","For each authored total, enumerate unordered sums with the stated allowable integer parts. Fill counts by number of summands, for both repeated and distinct modes."]
    a=[r["title"]+" - answer key",CREDIT,"","Counts are ordered by number of summands, including empty sum at length zero."]
    for row in r["cases"]:
        q.append(row["id"]+": total "+str(row["total"])+"; allowed "+str(row["parts"])+"; repeat lengths ____; distinct lengths ____")
        for mode in row["modes"]:
            a.append(row["id"]+" "+mode["mode"]+": length counts "+str(mode["counts_by_length"])+"; total "+str(mode["count"])+"; shortest/longest "+str(mode["nonzero_lengths"]))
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
        print("PartLength:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
