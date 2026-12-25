"""Exact symbolic number-line classroom absolute-deviation trace."""
import argparse,hashlib,io,json,re,sys,zipfile
from pathlib import Path
from fractions import Fraction as F
from upstream.medianinterval import audit,number
SCHEMA="athos.mediantrace.lesson.v1"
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
def evaluate(raw):
    if len(raw)>65536:raise ValueError("lesson too large")
    o=json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError("nonfinite")))
    fields(o,"schema title tiles probes")
    title=o["title"]
    if o["schema"]!=SCHEMA or type(title) is not str or not 1<=len(title)<=120 or title!=title.strip() or not title.isprintable():raise ValueError("invalid lesson")
    if type(o["tiles"]) is not list or not 1<=len(o["tiles"])<=64 or type(o["probes"]) is not list or len(o["probes"])>64:raise ValueError("1–64 symbolic tiles and 0–64 probes")
    tiles=[];ids=set()
    for t in o["tiles"]:
        fields(t,"id value weight")
        k=t["id"]
        if type(k) is not str or not re.fullmatch("[a-z][a-z0-9-]{0,39}",k) or k in ids:raise ValueError("unique tile ID required")
        ids.add(k);x,w=number(t["value"]),number(t["weight"])
        if w<0:raise ValueError("nonnegative weights required")
        tiles.append((x,w))
    parent=audit([[t["value"],t["weight"]] for t in o["tiles"]])
    total=sum((w for _,w in tiles),F(0));points=sorted({x for x,w in tiles if w});probe=[number(v) for v in o["probes"]]
    def loss(a):return sum((w*abs(x-a) for x,w in tiles),F(0))
    def values(a):
        less=sum((w for x,w in tiles if x<a),F(0));equal=sum((w for x,w in tiles if x==a),F(0));greater=total-less-equal
        return {"point":str(a),"loss":str(loss(a)),"left_slope":str(less-equal-greater),"right_slope":str(less+equal-greater)}
    knots=[values(x) for x in points];segments=[]
    for a,b in zip(points,points[1:]):
        l,r=loss(a),loss(b);s=(r-l)/(b-a)
        if s!=F(values(a)["right_slope"]) or s!=F(values(b)["left_slope"]):raise ArithmeticError("segment slope inconsistency")
        segments.append({"left":str(a),"right":str(b),"slope":str(s),"left_loss":str(l),"right_loss":str(r)})
    lo,hi=map(F,parent["minimizer_interval"]);minimum=F(parent["minimum_total_loss"])
    if loss(lo)!=minimum or loss(hi)!=minimum:raise ArithmeticError("native median mismatch")
    probes=[{**values(a),"distance_above_minimum":str(loss(a)-minimum),"on_minimum_interval":lo<=a<=hi} for a in probe]
    return {"schema":"athos.mediantrace.report.v1","title":title,"credit":CREDIT,"source_sha256":sha(raw),"parent":parent,"positive_knots":knots,"segments":segments,"left_tail_slope":str(-total),"right_tail_slope":str(total),"probes":probes}
def bundle(raw):
    r=evaluate(raw);v=r["parent"];lines=["# "+r["title"],CREDIT,"",f"Minimum interval {v['minimizer_interval']}; loss {v['minimum_total_loss']}; total weight {v['positive_weight_total']}","","Knot / loss / left and right slopes:"]
    for k in r["positive_knots"]:lines.append(f"{k['point']} | {k['loss']} | {k['left_slope']} / {k['right_slope']}")
    lines+=["","Between-knot segments:"]+[f"{s['left']} to {s['right']}: slope {s['slope']}; loss {s['left_loss']} -> {s['right_loss']}" for s in r["segments"]]
    lines+=["","Declared probes:"]+[f"{k['point']}: loss {k['loss']}; above minimum {k['distance_above_minimum']}; on interval {k['on_minimum_interval']}" for k in r["probes"]]
    files={"lesson.json":raw,"report.json":enc(r),"worksheet.txt":("\n".join(lines)+"\n").encode()}
    files["manifest.json"]=enc({"files":{k:sha(v) for k,v in sorted(files.items())}})
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w") as z:
        for k,v in sorted(files.items()):
            i=zipfile.ZipInfo(k,(2026,12,24,0,0,0));i.create_system=3;i.external_attr=0o100644<<16;z.writestr(i,v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    packet=out.getvalue()
    if len(packet)>MAX_PACKET:raise ValueError("packet exceeds shared 8 MiB replay bound")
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
        print("MedianTrace:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
