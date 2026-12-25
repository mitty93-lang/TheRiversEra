"""Fictional classroom percentile-rank arithmetic worksheet."""
import argparse,hashlib,io,json,re,sys,zipfile
from pathlib import Path
from fractions import Fraction as F
from upstream.quantilebench import number,compare
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
SCHEMA="rivers.percentilecards.lesson.v1"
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
def decimal(v):
    if type(v) is not str:raise ValueError("bounded quoted decimal expected")
    return number(v)
def read(p,limit):
    p=Path(p)
    if p.is_symlink() or not p.is_file():raise ValueError("regular local source required")
    with p.open("rb") as f:b=f.read(limit+1)
    if len(b)>limit:raise ValueError("file too large")
    return b
def evaluate(raw):
    if len(raw)>65536:raise ValueError("lesson too large")
    o=json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError("nonfinite")))
    fields(o,"schema title cards probabilities")
    title=o["title"]
    if o["schema"]!=SCHEMA or type(title) is not str or not 1<=len(title)<=120 or title!=title.strip() or not title.isprintable():raise ValueError("invalid lesson")
    if type(o["cards"]) is not list or not 1<=len(o["cards"])<=32 or type(o["probabilities"]) is not list or not 1<=len(o["probabilities"])<=32:raise ValueError("1–32 fictional cards and declared probabilities")
    seen=set();cards=[]
    for c in o["cards"]:
        fields(c,"id value");k=c["id"]
        if type(k) is not str or not re.fullmatch("[a-z][a-z0-9-]{0,31}",k) or k in seen:raise ValueError("unique card ID required")
        seen.add(k);cards.append((k,decimal(c["value"])))
    ps=list(map(decimal,o["probabilities"]))
    if any(not 0<=x<=1 for x in ps) or len(set(ps))!=len(ps):raise ValueError("distinct declared fractions in [0,1]")
    ordered=sorted(cards,key=lambda x:x[1]);s=[v for _,v in ordered];n=len(s);reports=[]
    def witness(h):
        if h<=1:
            return {"raw_rank":str(h),"lower_rank":1,"upper_rank":1,"fraction":str(F(0)),"lower_value":str(s[0]),"upper_value":str(s[0]),"result":str(s[0]),"clamped":h<1}
        if h>=n:
            return {"raw_rank":str(h),"lower_rank":n,"upper_rank":n,"fraction":str(F(0)),"lower_value":str(s[-1]),"upper_value":str(s[-1]),"result":str(s[-1]),"clamped":h>n}
        j=h.numerator//h.denominator;k=j if h==j else j+1;f=h-j
        return {"raw_rank":str(h),"lower_rank":j,"upper_rank":k,"fraction":str(f),"lower_value":str(s[j-1]),"upper_value":str(s[k-1]),"result":str((1-f)*s[j-1]+f*s[k-1]),"clamped":False}
    for p in ps:
        native=compare(s,p);empirical=n*p;j=max(1,-((-empirical.numerator)//empirical.denominator))
        w1={"raw_rank":str(empirical),"lower_rank":j,"upper_rank":j,"fraction":"0","lower_value":str(s[j-1]),"upper_value":str(s[j-1]),"result":str(s[j-1]),"clamped":empirical==0}
        ws={"type_1":w1,"type_7":witness(1+(n-1)*p),"type_8":witness((n+F(1,3))*p+F(1,3))}
        if any(F(w["result"])!=native[k] for k,w in ws.items()):raise ArithmeticError("native percentile differs from rank witness")
        reports.append({"probability":str(p),"methods":ws})
    return {"schema":"rivers.percentilecards.report.v1","title":title,"credit":CREDIT,"source_sha256":sha(raw),"sorted_cards":[{"rank":i,"id":k,"value":str(v)} for i,(k,v) in enumerate(ordered,1)],"results":reports}
def bundle(raw):
    r=evaluate(raw);o=json.loads(raw);q=["# "+r["title"],CREDIT,"","Sort the invented cards and compute each declared fraction using the three percentile conventions."];a=["# "+r["title"]+" — answer key",CREDIT,"","Sorted cards: "+", ".join(x["id"]+"="+x["value"] for x in r["sorted_cards"])]
    q += [x["id"]+"="+x["value"] for x in o["cards"]]
    for row in r["results"]:
        q.append("Fraction "+row["probability"]+": type1 _____; type7 _____; type8 _____")
        a.append("Fraction "+row["probability"])
        for k,w in row["methods"].items():a.append(k+": raw rank "+w["raw_rank"]+"; lower/upper "+str(w["lower_rank"])+"/"+str(w["upper_rank"])+"; interpolation fraction "+w["fraction"]+"; result "+w["result"])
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
        print("PercentileCards:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
