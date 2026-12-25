"""Abstract fraction classroom worksheet: compare neighboring Farey orders."""
from pathlib import Path
from fractions import Fraction as F
import argparse,hashlib,io,json,sys,zipfile
from upstream.fareywitness import farey
SCHEMA="athos.fractionneighbors.lesson.v1"
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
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
def read(p,limit):
    p=Path(p)
    if p.is_symlink() or not p.is_file():raise ValueError("regular local file required")
    with p.open("rb") as f:b=f.read(limit+1)
    if len(b)>limit:raise ValueError("file too large")
    return b
def frac(x):return str(F(*x))
def evaluate(raw):
    if len(raw)>65536:raise ValueError("lesson too large")
    o=json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError("nonfinite")))
    fields(o,"schema title orders")
    title=o["title"]
    if o["schema"]!=SCHEMA or type(title) is not str or not 1<=len(title)<=120 or title!=title.strip() or not title.isprintable():raise ValueError("invalid title/schema")
    orders=o["orders"]
    if type(orders) is not list or not 1<=len(orders)<=16 or any(type(n) is not int or not 1<=n<=40 for n in orders) or len(set(orders))!=len(orders):raise ValueError("1–16 distinct old orders 1–40 required")
    transitions=[]
    for n in orders:
        old=list(farey(n));new=list(farey(n+1));gaps=[]
        for a,b in zip(old,old[1:]):
            p,q=a;r,s=b
            mediant=(p+r,q+s)
            if r*q-p*s!=1 or q+s<=n:raise ArithmeticError("not neighboring fractions")
            inserted=mediant if q+s==n+1 else None
            gaps.append({"left":frac(a),"right":frac(b),"denominator_sum":q+s,"candidate_mediant":frac(mediant),"inserted":None if inserted is None else frac(inserted)})
        reconstructed=[old[0]]
        for gap,b in zip(gaps,old[1:]):
            if gap["inserted"] is not None:
                f=F(gap["inserted"]);reconstructed.append((f.numerator,f.denominator))
            reconstructed.append(b)
        if reconstructed!=new:raise ArithmeticError("neighbor insertion differs from native next sequence")
        transitions.append({"old_order":n,"new_order":n+1,"old_count":len(old),"new_count":len(new),"old_sequence":list(map(frac,old)),"new_sequence":list(map(frac,new)),"inserted_count":len(new)-len(old),"gaps":gaps})
    return {"schema":"athos.fractionneighbors.report.v1","title":title,"credit":CREDIT,"source_sha256":sha(raw),"transitions":transitions}
def bundle(raw):
    r=evaluate(raw);questions=["# "+r["title"],CREDIT,"","For each neighboring pair, compute the mediant and decide whether it enters the next order." ];answers=["# "+r["title"]+" — answer key",CREDIT,""]
    for t in r["transitions"]:
        questions+=["",f"Order {t['old_order']} -> {t['new_order']}"]
        answers+=["",f"Order {t['old_order']} -> {t['new_order']}; inserted {t['inserted_count']}"]
        for g in t["gaps"]:
            questions.append(f"{g['left']} | {g['right']} => ______")
            answers.append(f"{g['left']} | {g['right']} => mediant {g['candidate_mediant']}; denominator sum {g['denominator_sum']}; inserted {g['inserted'] if g['inserted'] is not None else 'no'}")
    files={"lesson.json":raw,"report.json":enc(r),"worksheet.txt":("\n".join(questions)+"\n").encode(),"answer-key.txt":("\n".join(answers)+"\n").encode()}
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
        print("FractionNeighbors:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
