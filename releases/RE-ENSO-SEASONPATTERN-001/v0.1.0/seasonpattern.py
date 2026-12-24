"""Fictional classroom seasonal episode-rule sensitivity workbook."""
from decimal import Decimal
from pathlib import Path
import argparse,base64,hashlib,json,re,sys
from upstream.seasonweave import runs,SEAS
ROOT=Path(__file__).resolve().parent
SCHEMA="rivers.seasonpattern.lesson.v1"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def canonical(o):return (json.dumps(o,ensure_ascii=True,sort_keys=True,separators=(",",":"))+"\n").encode("ascii")
def unique(pairs):
    o={}
    for k,v in pairs:
        if k in o:raise ValueError("duplicate field")
        o[k]=v
    return o
def fields(o,keys):
    if type(o) is not dict or set(o)!=set(keys):raise ValueError("unexpected fields")
def num(v):
    if type(v) is int:v=str(v)
    if type(v) is not str or not re.fullmatch(r"-?[0-9]{1,2}(?:\.[0-9]{1,2})?",v):raise ValueError("bounded decimal string required")
    x=Decimal(v)
    if abs(x)>5:raise ValueError("fictional anomaly exceeds bound")
    return x
def fmt(x):return "0" if x==0 else format(x.normalize(),"f")
def classify(values,t,m):
    sign=[1 if x>=t else -1 if x<=-t else 0 for x in values]
    i=0;events=[];membership=[0]*len(values)
    while i<len(sign):
        j=i+1
        while j<len(sign) and sign[j]==sign[i]:j+=1
        s=sign[i]
        if s and j-i>=m:
            membership[i:j]=[s]*(j-i)
            events.append({"kind":"positive" if s>0 else "negative","start":i+1,"end":j,"length":j-i,"extreme":fmt(max(values[i:j]) if s>0 else min(values[i:j])),"touches_start":i==0,"touches_end":j==len(sign)})
        i=j
    return {"events":events,"membership":membership}
def native_baseline(values):
    raw=("SEAS YR TOTAL ANOM\n"+"".join(f"{SEAS[i%12]} {2000+i//12} 0 {fmt(x)}\n" for i,x in enumerate(values))).encode("ascii")
    rec=runs(raw)
    labels={f"{2000+i//12} {SEAS[i%12]}":i+1 for i in range(len(values))}
    ev=[{"kind":"positive" if p["kind"]=="warm" else "negative","start":labels[p["start"]],"end":labels[p["end"]],"length":p["seasons"],"extreme":fmt(Decimal(p["peak_c"])),"touches_start":p["touches_start"],"touches_end":p["touches_end"]} for p in rec["episodes"]]
    return ev,rec["input_sha256"]
def analyze(raw):
    if len(raw)>32768:raise ValueError("lesson exceeds 32 KiB")
    o=json.loads(raw.decode("utf-8"),object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError("invalid number")))
    fields(o,("schema","cases"))
    if o["schema"]!=SCHEMA or type(o["cases"]) is not list or not 1<=len(o["cases"])<=6:raise ValueError("invalid lesson")
    report=[];ids=set()
    for c in o["cases"]:
        fields(c,("id","values","rules"))
        ident=c["id"]
        if type(ident) is not str or not re.fullmatch("case-[a-z][a-z0-9-]{0,29}",ident) or ident in ids:raise ValueError("bad/duplicate case id")
        ids.add(ident)
        if type(c["values"]) is not list or not 6<=len(c["values"])<=48 or type(c["rules"]) is not list or not 1<=len(c["rules"])<=8:raise ValueError("invalid values/rules array")
        vals=list(map(num,c["values"]))
        baseline=classify(vals,Decimal(".5"),5)
        native,pin=native_baseline(vals)
        if native!=baseline["events"]:raise ValueError("native baseline disagreement")
        comparisons=[];seen=set()
        for rule in c["rules"]:
            fields(rule,("threshold","minimum_length"))
            t=num(rule["threshold"]);m=rule["minimum_length"]
            if not Decimal(".1")<=t<=2 or type(m) is not int or not 1<=m<=12 or (t,m) in seen:raise ValueError("invalid/duplicate rule")
            seen.add((t,m));r=classify(vals,t,m)
            changes=[{"position":i,"baseline":a,"alternative":b} for i,(a,b) in enumerate(zip(baseline["membership"],r["membership"]),1) if a!=b]
            comparisons.append({"threshold":fmt(t),"minimum_length":m,"events":r["events"],"membership":r["membership"],"changes":changes,"new_members":sum(a==0 and b!=0 for a,b in zip(baseline["membership"],r["membership"])),"removed_members":sum(a!=0 and b==0 for a,b in zip(baseline["membership"],r["membership"]))})
        report.append({"id":ident,"fictional_values":list(map(fmt,vals)),"baseline":{"threshold":"0.5","minimum_length":5,"events":baseline["events"],"membership":baseline["membership"],"native_fixture_sha256":pin},"alternatives":comparisons})
    return {"schema":"rivers.seasonpattern.report.v1","source_base64":base64.b64encode(raw).decode(),"source_sha256":sha(raw),"engine_sha256":sha(Path(__file__).read_bytes()),"seasonweave_sha256":sha((ROOT/"upstream/seasonweave.py").read_bytes()),"credit":"Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC","cases":report}
def read(path,limit):
    p=Path(path)
    if p.is_symlink() or not p.is_file():raise ValueError("regular local file required")
    with p.open("rb") as f:r=f.read(limit+1)
    if len(r)>limit:raise ValueError("file too large")
    return r
def main():
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest="action",required=True)
    q=s.add_parser("study");q.add_argument("lesson");q.add_argument("report")
    q=s.add_parser("verify");q.add_argument("report");q.add_argument("pin")
    a=p.parse_args()
    try:
        if a.action=="study":
            raw=canonical(analyze(read(a.lesson,32768)))
            with Path(a.report).open("xb") as f:f.write(raw)
            print(sha(raw));return 0
        raw=read(a.report,1048576)
        if sha(raw)!=a.pin:raise ValueError("report pin mismatch")
        o=json.loads(raw.decode("utf-8"),object_pairs_hook=unique)
        if raw!=canonical(analyze(base64.b64decode(o["source_base64"],validate=True))):raise ValueError("report replay mismatch")
        print("Verified",a.pin);return 0
    except (ValueError,OSError,KeyError,TypeError,RecursionError) as e:
        print("SeasonPattern Studio:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
