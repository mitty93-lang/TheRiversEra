"""Exact abstract classroom cubic Bernstein identities across declared rational partitions."""
import argparse,csv,hashlib,html,io,json,math,re,sys,zipfile
from fractions import Fraction as F
from pathlib import Path
from native.curve import split
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
def sha(b):return hashlib.sha256(b).hexdigest()
def wire(x):return (json.dumps(x,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)+"\n").encode()
def unique(p):
    d={}
    for k,v in p:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def reject(v):raise ValueError("nonfinite")
def keys(x,s):
    if type(x)is not dict or set(x)!=set(s.split()):raise ValueError("unexpected fields")
def rat(x):
    if type(x)is int:
        v=F(x)
    elif type(x)is str and re.fullmatch(r"-?(?:0|[1-9][0-9]{0,3})(?:/[1-9][0-9]{0,2})?",x):v=F(x)
    else:raise ValueError("bounded rational required")
    if abs(v)>20 or v.denominator>100:raise ValueError("classroom rational bound")
    return v
def label(x):
    if type(x)is not str or not re.fullmatch("case-[a-z][a-z0-9-]{0,31}",x):raise ValueError("case ID required")
    return x
def point(x):
    if type(x)is not list or len(x)!=2:raise ValueError("exact pair required")
    return tuple(map(rat,x))
def evaluate(p,t):
    return tuple(sum(F(math.comb(3,i))*q[k]*t**i*(1-t)**(3-i) for i,q in enumerate(p)) for k in range(2))
def serial(p):return [str(x) for x in p]
SAMPLES=[F(i,4) for i in range(5)]
def inspect(c):
    keys(c,"id points splits");name=label(c["id"])
    if type(c["points"])is not list or len(c["points"])!=4:raise ValueError("four abstract coefficient points required")
    p=list(map(point,c["points"]));s=c["splits"]
    if type(s)is not list or len(s)>5:raise ValueError("at most five interior splits")
    s=list(map(rat,s))
    if any(not 0<x<1 for x in s) or any(a>=b for a,b in zip(s,s[1:])):raise ValueError("strict increasing interior splits required")
    bounds=[F(0),*s,F(1)];rest=p;pieces=[]
    for i,(a,b) in enumerate(zip(bounds,bounds[1:])):
        if b<1:
            part,rest=split(rest,(b-a)/(1-a))
        else:part=rest
        sample=[]
        for u in SAMPLES:
            global_t=a+(b-a)*u;local=evaluate(part,u);original=evaluate(p,global_t)
            if local!=original:raise ValueError("exact polynomial identity failed")
            sample.append({"local":str(u),"global":str(global_t),"piece_value":serial(local),"original_value":serial(original),"match":True})
        pieces.append({"index":i+1,"interval":[str(a),str(b)],"coefficients":[serial(q) for q in part],"samples":sample})
    if any(x["coefficients"][-1]!=y["coefficients"][0] for x,y in zip(pieces,pieces[1:])):raise ValueError("adjacent endpoint mismatch")
    return {"id":name,"original_coefficients":[serial(q) for q in p],"splits":list(map(str,s)),"pieces":pieces,"adjacent_endpoint_identity":True}
def study(raw):
    x=json.loads(raw.decode("utf-8"),object_pairs_hook=unique,parse_constant=reject);keys(x,"schema cases")
    if x["schema"]!="athos.curvesplit.classroom.v1" or type(x["cases"])is not list or not 1<=len(x["cases"])<=12:raise ValueError("invalid classroom worksheet")
    rows=[inspect(c) for c in x["cases"]]
    if len({r["id"] for r in rows})!=len(rows):raise ValueError("duplicate case ID")
    return {"schema":"athos.curvesplit.report.v1","credit":CREDIT,"source_sha256":sha(raw),"cases":rows}
def packet(raw):
    r=study(raw);buf=io.StringIO(newline="");w=csv.writer(buf,lineterminator="\n");w.writerow(["case","piece","global_start","global_end","local_sample","global_sample","piece_x","piece_y","original_x","original_y","match"]);sections=[]
    for c in r["cases"]:
        rows=[]
        for p in c["pieces"]:
            for s in p["samples"]:
                vals=[p["index"],*p["interval"],s["local"],s["global"],*s["piece_value"],*s["original_value"],str(s["match"]).lower()]
                w.writerow([c["id"],*vals]);rows.append("<tr>"+"".join("<td>"+html.escape(str(v))+"</td>" for v in vals)+"</tr>")
        sections.append("<h2>"+html.escape(c["id"])+"</h2><p>Original coefficients: "+html.escape(json.dumps(c["original_coefficients"]))+"</p><p>Piece coefficients: "+html.escape(json.dumps([p["coefficients"] for p in c["pieces"]]))+"</p><table><caption>Exact rational identity samples</caption><thead><tr>"+"".join("<th scope=col>"+k+"</th>" for k in ["Piece","Start","End","Local sample","Global sample","Piece x","Piece y","Original x","Original y","Match"])+"</tr></thead><tbody>"+"".join(rows)+"</tbody></table>")
    page=("<!doctype html><html lang=en><meta charset=utf-8><title>CurveSplit classroom workshop</title><style>body{font:16px system-ui;margin:2rem}table{border-collapse:collapse}td,th{padding:.3rem;border:1px solid #777}</style><main><h1>Abstract polynomial subdivision identities</h1><p>"+CREDIT+"</p>"+"".join(sections)+"</main></html>").encode()
    files={"input.json":raw,"report.json":wire(r),"samples.csv":buf.getvalue().encode(),"report.html":page};files["SHA256SUMS"]="".join(f"{sha(v)}  {k}\n" for k,v in sorted(files.items())).encode()
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w") as z:
        for k,v in sorted(files.items()):
            i=zipfile.ZipInfo(k,(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,v)
    return out.getvalue()
def read(p):
    p=Path(p)
    if p.is_symlink() or not p.is_file():raise ValueError("regular local input required")
    with p.open("rb") as f:b=f.read(32769)
    if len(b)>32768:raise ValueError("32 KiB input limit")
    return b
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("mode",choices=("study","export","verify"));p.add_argument("source");p.add_argument("archive",nargs="?");a=p.parse_args()
    try:
        raw=read(a.source)
        if a.mode=="study":
            if a.archive:raise ValueError("unexpected archive")
            print(wire(study(raw)).decode(),end="");return
        if not a.archive:raise ValueError("archive required")
        expected=packet(raw);q=Path(a.archive)
        if a.mode=="export":
            with q.open("xb") as f:f.write(expected)
        elif q.is_symlink() or not q.is_file() or q.stat().st_size!=len(expected) or q.read_bytes()!=expected:raise ValueError("archive mismatch")
        print(wire({"archive_sha256":sha(expected),"mode":a.mode}).decode(),end="")
    except (ValueError,TypeError,KeyError,RecursionError,OverflowError,ArithmeticError,OSError):p.exit(2,"CurveSplit workshop rejected: invalid worksheet or archive mismatch\n")
if __name__=="__main__":main()
