"""Exact arithmetic interval workshop with finite-grid and partition comparisons."""
import argparse,csv,hashlib,html,io,itertools,json,re
from decimal import Decimal,localcontext
from fractions import Fraction as F
from pathlib import Path
from boundcheck import evaluate,parse,unique
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
def enc(o):return (json.dumps(o,sort_keys=True,indent=2)+"\n").encode()
def read(p):
    with p.open("rb") as f:b=f.read(65537)
    if len(b)>65536:raise ValueError("lesson exceeds 64 KiB")
    return b,json.loads(b,object_pairs_hook=unique)
def decimal(f):
    with localcontext() as ctx:
        ctx.prec=40
        s=format(Decimal(f.numerator)/Decimal(f.denominator),"f")
    if F(s)!=f:raise ValueError("nonterminating partition endpoint")
    return s
def interval_map(r):return {x["name"]:(F(x["lower"]),F(x["upper"])) for x in r["steps"]}
def scalar(values,steps):
    v=dict(values);out={}
    for s in steps:
        a,b=v[s["left"]],v[s["right"]];op=s["op"]
        if op=="add":z=a+b
        elif op=="subtract":z=a-b
        elif op=="multiply":z=a*b
        else:z=a/b
        if z.numerator.bit_length()>256 or z.denominator.bit_length()>256:raise ValueError("sample exceeds exact arithmetic limit")
        v[s["name"]]=z;out[s["name"]]=z
    return out
def study(spec):
    if type(spec)is not dict or set(spec)!={"inputs","steps"} or type(spec["inputs"])is not dict or not 1<=len(spec["inputs"])<=6 or type(spec["steps"])is not list or not 1<=len(spec["steps"])<=16:raise ValueError("classroom limits: 1–6 inputs, 1–16 steps")
    for b in spec["inputs"].values():
        if type(b)is not list or len(b)!=2 or any(type(v)is not str or not re.fullmatch(r"-?[0-9]{1,6}(?:\.[0-9]{1,6})?",v) for v in b):raise ValueError("bounded classroom decimal endpoints")
    native=evaluate(spec);original=interval_map(native);names=sorted(spec["inputs"])
    intervals={k:tuple(map(parse,spec["inputs"][k])) for k in names}
    grids=[];pieces=[]
    for k in names:
        l,h=intervals[k];m=(l+h)/2
        grids.append(sorted({l,m,h}));pieces.append([(l,h)] if l==h else [(l,m),(m,h)])
    # Refine by partitioning the entire input box; union includes every input point.
    sub={k:[] for k in original};partitions=0
    for box in itertools.product(*pieces):
        inp={k:[decimal(a),decimal(b)] for k,(a,b) in zip(names,box)}
        subr=interval_map(evaluate({"inputs":inp,"steps":spec["steps"]}));partitions+=1
        for k,(a,b) in subr.items():
            lo,hi=original[k]
            if not lo<=a<=b<=hi:raise ValueError("partition arithmetic enclosure mismatch")
            sub[k].append((a,b))
    refined={k:(min(a for a,b in rows),max(b for a,b in rows)) for k,rows in sub.items()}
    extrema={}
    count=0
    for grid in itertools.product(*grids):
        v=dict(zip(names,grid));results=scalar(v,spec["steps"]);count+=1
        for k,z in results.items():
            a,b=refined[k]
            if not a<=z<=b:raise ValueError("sample outside refined enclosure")
            if k not in extrema:extrema[k]=[z,z,v,v]
            else:
                if z<extrema[k][0]:extrema[k][0]=z;extrema[k][2]=v
                if z>extrema[k][1]:extrema[k][1]=z;extrema[k][3]=v
    deps={k:{k} for k in names};rows=[]
    for st in spec["steps"]:
        k,l,r=st["name"],st["left"],st["right"];deps[k]=deps[l]|deps[r]
        a,b=original[k];c,d=refined[k];lo,hi,lw,hw=extrema[k]
        rows.append({"name":k,"operation":st["op"],"shared_input_dependencies":sorted(deps[l]&deps[r]),"original":[str(a),str(b)],"partition_union":[str(c),str(d)],"sample_range":[str(lo),str(hi)],"width_reduction":str((b-a)-(d-c)),"sample_lower_witness":{x:str(y) for x,y in lw.items()},"sample_upper_witness":{x:str(y) for x,y in hw.items()}})
    return {"native":native,"partition_count":partitions,"sample_count":count,"steps":rows}
def analyze(doc):
    if type(doc)is not dict or set(doc)!={"cases"} or type(doc["cases"])is not list or not 1<=len(doc["cases"])<=6:raise ValueError("1–6 cases required")
    out=[];seen=set()
    for c in doc["cases"]:
        if type(c)is not dict or set(c)!={"id","recipe"} or type(c["id"])is not str or not re.fullmatch(r"[a-z][a-z0-9_-]{0,47}",c["id"]) or c["id"] in seen:raise ValueError("invalid case")
        seen.add(c["id"]);out.append({"id":c["id"],**study(c["recipe"])})
    return out
def csv_report(record):
    b=io.StringIO(newline="");w=csv.writer(b,lineterminator="\n")
    w.writerow(["case","step","operation","shared_inputs","original_lower","original_upper","partition_lower","partition_upper","sample_lower","sample_upper","width_reduction","partitions","samples"])
    for c in record["cases"]:
        for r in c["steps"]:w.writerow([c["id"],r["name"],r["operation"],";".join(r["shared_input_dependencies"]),*r["original"],*r["partition_union"],*r["sample_range"],r["width_reduction"],c["partition_count"],c["sample_count"]])
    return b.getvalue().encode()
def render(record):
    e=lambda v:html.escape(str(v),quote=True)
    b=['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>BoundCheck Interval Workshop</title><style>body{font:16px system-ui;max-width:940px;margin:auto;padding:1rem;color:#14354b}table{border-collapse:collapse;width:100%}th,td{border:1px solid #9bacbc;padding:.45rem;text-align:left}svg{width:100%;max-height:150px;display:block}section{break-inside:avoid}</style><h1>BoundCheck Interval Workshop</h1><p>Blue: original conservative enclosure. Green: union of refined sub-box enclosures. Orange: finite sample range. The orange range is not a proof of continuous extrema.</p>']
    for c in record["cases"]:
        b.append("<section><h2>"+e(c["id"])+"</h2><p>"+e(c["partition_count"])+" partitions; "+e(c["sample_count"])+" exact sampled assignments.</p>")
        for r in c["steps"]:
            lo,hi=map(F,r["original"]);width=hi-lo
            def scale(x):return 30+float((F(x)-lo)*F(540)/width) if width else 300
            b.append("<h3>"+e(r["name"])+"</h3><svg role=\"img\" aria-label=\"Original, partition and finite sample ranges\" viewBox=\"0 0 600 100\">")
            for key,color,y in (("original","#1766a1",15),("partition_union","#287c53",45),("sample_range","#d47b20",75)):
                a,d=map(scale,r[key]);b.append(f'<line x1="{a:.4f}" y1="{y}" x2="{d:.4f}" y2="{y}" stroke="{color}" stroke-width="5"/><circle cx="{a:.4f}" cy="{y}" r="4" fill="{color}"/><circle cx="{d:.4f}" cy="{y}" r="4" fill="{color}"/>')
            b.append("</svg><table><tbody>")
            for k in ("original","partition_union","sample_range","width_reduction","shared_input_dependencies"):
                b.append("<tr><th>"+e(k.replace("_"," "))+"</th><td>"+e(r[k])+"</td></tr>")
            b.append("</tbody></table>")
        b.append("</section>")
    b.append("<p>Source SHA-256: "+e(record["source_sha256"])+"</p><p>"+e(CREDIT)+"</p></html>")
    return "".join(b).encode()
def main():
    p=argparse.ArgumentParser(description=__doc__);q=p.add_subparsers(dest="action",required=True)
    for action in ("study","verify"):
        a=q.add_parser(action);a.add_argument("lesson",type=Path);a.add_argument("folder",type=Path)
    a=p.parse_args()
    try:
        raw,doc=read(a.lesson);record={"schema":"athos.boundcheck.workshop.v1","source_sha256":hashlib.sha256(raw).hexdigest(),"cases":analyze(doc)}
        files={"study.json":enc(record),"ranges.csv":csv_report(record),"report.html":render(record)}
        if a.action=="study":
            a.folder.mkdir()
            for n,b in files.items():
                with (a.folder/n).open("xb") as f:f.write(b)
        else:
            if any((a.folder/n).read_bytes()!=b for n,b in files.items()):raise ValueError("saved study differs")
        print(json.dumps({"action":a.action,"cases":len(record["cases"]),"samples":sum(c["sample_count"] for c in record["cases"]),"partitions":sum(c["partition_count"] for c in record["cases"]),"source_sha256":record["source_sha256"]},sort_keys=True))
    except (OSError,ValueError,TypeError,KeyError,ZeroDivisionError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
