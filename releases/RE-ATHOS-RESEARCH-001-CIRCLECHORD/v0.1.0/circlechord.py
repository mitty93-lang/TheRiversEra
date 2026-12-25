"""Exact abstract circle chord classroom worksheet."""
import argparse,hashlib,io,json,re,sys,zipfile
from fractions import Fraction as F
from pathlib import Path
from upstream.circlethrough import audit,point
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
SCHEMA="athos.circlechord.lesson.v1"
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,ensure_ascii=True,indent=2)+"\n").encode()
def pairs(items):
    d={}
    for k,v in items:
        if k in d:raise ValueError("duplicate JSON field")
        d[k]=v
    return d
def fields(d,keys):
    if type(d) is not dict or set(d)!=set(keys.split()):raise ValueError("unexpected fields")
def read(p,limit):
    p=Path(p)
    if p.is_symlink() or not p.is_file():raise ValueError("regular local file required")
    with p.open("rb") as f:b=f.read(limit+1)
    if len(b)>limit:raise ValueError("file size limit")
    return b
def evaluate(raw):
    if len(raw)>65536:raise ValueError("lesson too large")
    o=json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError("nonfinite")))
    fields(o,"schema title points chords")
    if o["schema"]!=SCHEMA or type(o["title"]) is not str or not 1<=len(o["title"])<=120 or not o["title"].isprintable() or o["title"]!=o["title"].strip():raise ValueError("invalid lesson")
    if type(o["chords"]) is not list or not 1<=len(o["chords"])<=32:raise ValueError("1–32 chords required")
    circle=audit({"points":o["points"],"probes":[]});cx,cy=map(F,circle["center"]);r2=F(circle["radius_squared"])
    rows=[];seen=set()
    for c in o["chords"]:
        fields(c,"id endpoints")
        k=c["id"]
        if type(k) is not str or not re.fullmatch("[a-z][a-z0-9-]{0,39}",k) or k in seen:raise ValueError("unique chord ID required")
        seen.add(k)
        if type(c["endpoints"]) is not list or len(c["endpoints"])!=2:raise ValueError("two endpoints required")
        a,b=map(point,c["endpoints"])
        if a==b:raise ValueError("coincident endpoints")
        if any((x-cx)**2+(y-cy)**2!=r2 for x,y in (a,b)):raise ValueError("endpoint not on circle")
        m=[(a[i]+b[i])/2 for i in range(2)]
        l2=sum((a[i]-b[i])**2 for i in range(2));d2=(m[0]-cx)**2+(m[1]-cy)**2
        dot=(m[0]-cx)*(b[0]-a[0])+(m[1]-cy)*(b[1]-a[1])
        if dot!=0 or d2+l2/4!=r2:raise ArithmeticError("chord identity not reconciled")
        rows.append({"id":k,"endpoints":[list(map(str,a)),list(map(str,b))],"midpoint":list(map(str,m)),"length_squared":str(l2),"center_midpoint_distance_squared":str(d2),"orthogonality_dot":str(dot),"radius_identity":str(d2+l2/4),"diameter":d2==0})
    groups={}
    for row in rows:groups.setdefault(F(row["length_squared"]),[]).append(row["id"])
    return {"schema":"athos.circlechord.report.v1","credit":CREDIT,"title":o["title"],"source_sha256":sha(raw),"center":circle["center"],"radius_squared":str(r2),"chords":rows,"equal_length_groups":[{"length_squared":str(k),"ids":groups[k]} for k in sorted(groups)]}
def bundle(raw):
    report=evaluate(raw)
    lines=["# "+report["title"],"",CREDIT,"","Exact classroom chord relations",f"Circle center: {report['center']}; squared radius: {report['radius_squared']}",""]
    for row in report["chords"]:lines.append(f"- {row['id']}: midpoint {row['midpoint']}; squared length {row['length_squared']}; squared center distance {row['center_midpoint_distance_squared']}; dot {row['orthogonality_dot']}; diameter {row['diameter']}.")
    lines+=["","Squared length groups:"]+[f"- {r['length_squared']}: "+", ".join(r["ids"]) for r in report["equal_length_groups"]]
    files={"lesson.json":raw,"report.json":enc(report),"worksheet.txt":("\n".join(lines)+"\n").encode()}
    files["manifest.json"]=enc({"files":{k:sha(v) for k,v in sorted(files.items())}})
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w") as z:
        for k,v in sorted(files.items()):
            i=zipfile.ZipInfo(k,(2026,12,24,0,0,0));i.create_system=3;i.external_attr=0o100644<<16;z.writestr(i,v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()
def main():
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest="cmd",required=True)
    b=s.add_parser("build");b.add_argument("lesson");b.add_argument("packet",type=Path)
    v=s.add_parser("verify");v.add_argument("lesson");v.add_argument("packet",type=Path);v.add_argument("pin")
    a=p.parse_args()
    try:
        packet=bundle(read(a.lesson,65536))
        if a.cmd=="build":
            if a.packet.suffix.lower()!=".zip":raise ValueError("ZIP required")
            with a.packet.open("xb") as f:f.write(packet)
            print(sha(packet))
        else:
            existing=read(a.packet,1048576)
            if sha(existing)!=a.pin or existing!=packet:raise ValueError("exact replay mismatch")
            print("Verified",a.pin)
        return 0
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError,RecursionError) as e:
        print("CircleChord:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
