"""Fictional numbered-tile partitions: compare exact classroom sums of squares."""
import argparse,hashlib,io,json,re,sys,zipfile
from pathlib import Path
from fractions import Fraction as F
from upstream.variancepartition import audit,n
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
SCHEMA="athos.partitiontiles.lesson.v1"
MAX_PACKET=8*1024*1024
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,ensure_ascii=True,indent=2)+"\n").encode()
def pairs(items):
    d={}
    for k,v in items:
        if k in d:raise ValueError("duplicate JSON field")
        d[k]=v
    return d
def fields(o,keys):
    if type(o) is not dict or set(o)!=set(keys.split()):raise ValueError("unexpected fields")
def ident(x):
    return type(x) is str and re.fullmatch("[a-z][a-z0-9-]{0,39}",x) is not None
def read(p,limit):
    p=Path(p)
    if p.is_symlink() or not p.is_file():raise ValueError("regular local file required")
    with p.open("rb") as f:b=f.read(limit+1)
    if len(b)>limit:raise ValueError("file too large")
    return b
def evaluate(raw):
    if len(raw)>65536:raise ValueError("lesson too large")
    o=json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError("nonfinite")))
    fields(o,"schema title tiles partitions")
    title=o["title"]
    if o["schema"]!=SCHEMA or type(title) is not str or not 1<=len(title)<=120 or not title.isprintable() or title!=title.strip():raise ValueError("invalid lesson")
    if type(o["tiles"]) is not dict or not 2<=len(o["tiles"])<=100 or not all(ident(k) for k in o["tiles"]):raise ValueError("2–100 symbolic tiles required")
    values={k:n(v) for k,v in o["tiles"].items()};total=sum(values.values());center=total/len(values);ss=sum((x-center)**2 for x in values.values())
    if type(o["partitions"]) is not list or not 1<=len(o["partitions"])<=20:raise ValueError("1–20 declared partitions")
    rows=[];seen=set()
    for p in o["partitions"]:
        fields(p,"id groups")
        if not ident(p["id"]) or p["id"] in seen:raise ValueError("unique partition ID required")
        seen.add(p["id"]);g=p["groups"]
        if type(g) is not dict or not 2<=len(g)<=len(values) or not all(ident(k) for k in g):raise ValueError("2 or more named nonempty groups")
        keys=[]
        for ids in g.values():
            if type(ids) is not list or not ids or not all(ident(k) and k in values for k in ids):raise ValueError("unknown/invalid tile")
            keys.extend(ids)
        if len(keys)!=len(values) or set(keys)!=set(values):raise ValueError("each frozen tile required exactly once")
        result=audit({k:[o["tiles"][i] for i in ids] for k,ids in g.items()})
        if F(result["ss_total"])!=ss or F(result["grand_mean"])!=center:raise ArithmeticError("fixed tile invariants differ")
        groups=[]
        for k,ids in sorted(g.items()):
            avg=sum(values[i] for i in ids)/len(ids)
            groups.append({"id":k,"tiles":ids,"count":len(ids),"mean":str(avg),"within_contribution":str(sum((values[i]-avg)**2 for i in ids)),"between_contribution":str(len(ids)*(avg-center)**2)})
        rows.append({"id":p["id"],"native":result,"groups":groups})
    return {"schema":"athos.partitiontiles.report.v1","title":title,"credit":CREDIT,"source_sha256":sha(raw),"tile_count":len(values),"grand_mean":str(center),"total_ss_invariant":str(ss),"partitions":rows}
def bundle(raw):
    report=evaluate(raw);lines=["# "+report["title"],CREDIT,"",f"Frozen tiles: {report['tile_count']}; grand mean {report['grand_mean']}; total squared deviations {report['total_ss_invariant']}",""]
    for row in report["partitions"]:
        v=row["native"];lines.append(f"{row['id']}: within {v['ss_within']}; between {v['ss_between']}; total {v['ss_total']}")
        for g in row["groups"]:lines.append(f"  {g['id']}: tiles {', '.join(g['tiles'])}; mean {g['mean']}; within {g['within_contribution']}; between {g['between_contribution']}")
    files={"lesson.json":raw,"report.json":enc(report),"worksheet.txt":("\n".join(lines)+"\n").encode()}
    files["manifest.json"]=enc({"files":{k:sha(v) for k,v in sorted(files.items())}})
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w") as z:
        for k,v in sorted(files.items()):
            i=zipfile.ZipInfo(k,(2026,12,24,0,0,0));i.create_system=3;i.external_attr=0o100644<<16;z.writestr(i,v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    packet=out.getvalue()
    if len(packet)>MAX_PACKET:raise ValueError("packet exceeds 8 MiB replay limit")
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
            found=read(a.packet,MAX_PACKET)
            if sha(found)!=a.pin or found!=packet:raise ValueError("exact replay mismatch")
            print("Verified",a.pin)
        return 0
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError,RecursionError) as e:
        print("PartitionTiles:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
