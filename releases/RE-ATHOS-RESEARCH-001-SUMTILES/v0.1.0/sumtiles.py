"""Elementary classroom finite symbolic tile sums and exact multiplicities."""
import argparse,collections,hashlib,io,itertools,json,re,sys,zipfile
from pathlib import Path
from fractions import Fraction as F
from upstream.massconvolution import compute
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
SCHEMA="athos.sumtiles.lesson.v1"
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
def evaluate(raw):
    if len(raw)>65536:raise ValueError("lesson too large")
    o=json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError("nonfinite")))
    fields(o,"schema title piles")
    title=o["title"]
    if o["schema"]!=SCHEMA or type(title) is not str or not 1<=len(title)<=120 or title!=title.strip() or not title.isprintable():raise ValueError("invalid lesson")
    if type(o["piles"]) is not list or not 2<=len(o["piles"])<=4:raise ValueError("2–4 invented piles required")
    ids=set();terms=[];piles=[]
    for p in o["piles"]:
        fields(p,"id tiles")
        if not ident(p["id"]) or p["id"] in ids or type(p["tiles"]) is not list or not 1<=len(p["tiles"])<=6:raise ValueError("invalid pile")
        ids.add(p["id"]);seen=set();rows=[]
        for t in p["tiles"]:
            fields(t,"id value")
            if not ident(t["id"]) or t["id"] in seen or type(t["value"]) is not int or not -20<=t["value"]<=20:raise ValueError("unique labeled integer tile required")
            seen.add(t["id"]);rows.append((t["id"],t["value"]))
        piles.append(rows);counts=collections.Counter(v for _,v in rows);terms.append([[v,str(F(n,len(rows)))] for v,n in sorted(counts.items())])
    # Enumerate one symbolic tile per pile. Identically valued tiles retain distinct labels.
    groups=collections.defaultdict(list);total=0
    for combo in itertools.product(*piles):
        s=sum(v for _,v in combo);groups[s].append([k for k,_ in combo]);total+=1
    distribution=[{"sum":s,"tuple_count":len(groups[s]),"fraction":str(F(len(groups[s]),total)),"tuples":groups[s]} for s in sorted(groups)]
    native=compute({"independent_terms":terms,"threshold":min(groups)})
    if native["pmf"]!=[[r["sum"],r["fraction"]] for r in distribution]:raise ArithmeticError("native distribution differs from labeled enumeration")
    mean=sum((F(s*len(v),total) for s,v in groups.items()),F(0));var=sum(((s-mean)**2*F(len(v),total) for s,v in groups.items()),F(0))
    if F(native["mean"])!=mean or F(native["variance"])!=var:raise ArithmeticError("native moment mismatch")
    return {"schema":"athos.sumtiles.report.v1","title":title,"credit":CREDIT,"source_sha256":sha(raw),"pile_order":[p["id"] for p in o["piles"]],"tile_counts":[len(p) for p in piles],"total_labeled_tuples":total,"distribution":distribution,"native":native}
def bundle(raw):
    r=evaluate(raw);o=json.loads(raw);q=["# "+r["title"],CREDIT,"","Take one labeled tile from each fictional pile. Group all possible tuples by their integer sum."]
    for p in o["piles"]:q.append(p["id"]+": "+", ".join(t["id"]+"="+str(t["value"]) for t in p["tiles"]))
    q+=["","Total labeled tuples _____; sum groups and fractions _____"]
    a=["# "+r["title"]+" — answer key",CREDIT,"",f"Total tuples {r['total_labeled_tuples']}"]
    for row in r["distribution"]:a.append(f"Sum {row['sum']}: {row['tuple_count']} tuples, fraction {row['fraction']}: "+", ".join("/".join(t) for t in row["tuples"]))
    a += ["",f"Exact mean {r['native']['mean']}; exact variance {r['native']['variance']}"]
    files={"lesson.json":raw,"report.json":enc(r),"worksheet.txt":("\n".join(q)+"\n").encode(),"answer-key.txt":("\n".join(a)+"\n").encode()}
    files["manifest.json"]=enc({"files":{k:sha(v) for k,v in sorted(files.items())}})
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w") as z:
        for k,v in sorted(files.items()):
            i=zipfile.ZipInfo(k,(2026,12,24,0,0,0));i.create_system=3;i.external_attr=0o100644<<16;z.writestr(i,v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    b=out.getvalue()
    if len(b)>MAX_PACKET:raise ValueError("packet exceeds shared 8 MiB bound")
    return b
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
        print("SumTiles:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
