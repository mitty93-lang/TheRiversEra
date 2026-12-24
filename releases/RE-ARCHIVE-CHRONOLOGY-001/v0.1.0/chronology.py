"""Offline fictional classroom edition-date chronology review."""
from datetime import date
from pathlib import Path
import argparse,base64,hashlib,json,re,sys
from upstream.archivewindow import audit
ROOT=Path(__file__).resolve().parent
SCHEMA="rivers.chronology.lesson.v1"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def canonical(obj):return (json.dumps(obj,sort_keys=True,ensure_ascii=True,separators=(",",":"))+"\n").encode("ascii")
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def fields(obj,keys):
    if type(obj) is not dict or set(obj)!=set(keys):raise ValueError("unexpected or missing fields")
def label(v):
    if type(v) is not str or not 1<=len(v)<=100 or v!=v.strip() or not v.isprintable():raise ValueError("invalid fictional title")
    return v
def relations(a,b):
    # Each endpoint represents a single unknown date, not a duration.
    lo,hi=a;left,right=b
    result={}
    if lo<right:result["before"]=[str(lo),str(right)]
    if max(lo,left)<=min(hi,right):x=str(max(lo,left));result["same"]=[x,x]
    if hi>left:result["after"]=[str(hi),str(left)]
    return result
def analyze(raw):
    if len(raw)>65536:raise ValueError("lesson exceeds 64 KiB")
    o=json.loads(raw.decode("utf-8"),object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError("invalid number")))
    fields(o,("schema","title","records","claims"))
    if o["schema"]!=SCHEMA or type(o["records"]) is not list or not 2<=len(o["records"])<=24 or type(o["claims"]) is not list or len(o["claims"])>60:raise ValueError("invalid lesson bounds")
    label(o["title"]);records={};windows={}
    for item in o["records"]:
        fields(item,("id","title","date"))
        i=item["id"];d=item["date"]
        if type(i) is not str or not re.fullmatch("item-[a-z][a-z0-9-]{0,25}",i) or i in records:raise ValueError("invalid or duplicate item id")
        label(item["title"])
        if type(d) is not str or not re.fullmatch(r"[0-9]{4}(?:-[0-9]{2}(?:-[0-9]{2})?)?",d):raise ValueError("one closed date of day, month or year precision required")
        record=audit([d])["records"][0];bounds=tuple(date.fromisoformat(x) for x in record["possible"])
        records[i]={"id":i,"title":item["title"],"date":d,"earliest":str(bounds[0]),"latest":str(bounds[1]),"precision":record["precision"][0]};windows[i]=bounds
    keys=list(records);pairs=[];edges=[]
    for j,i in enumerate(keys):
        for k in keys[j+1:]:
            r=relations(windows[i],windows[k]);certain=next(iter(r)) if len(r)==1 else None
            pairs.append({"left":i,"right":k,"possible_relations":list(r),"certain_relation":certain,"witness_dates":r})
            if certain=="before":edges.append([i,k])
            if certain=="after":edges.append([k,i])
    # Layering of only definite strict-order relationships. Within a layer no order asserted.
    remaining=set(keys);layers=[]
    while remaining:
        layer=sorted(i for i in remaining if not any(v==i and u in remaining for u,v in edges))
        if not layer:raise ValueError("strict relation cycle")
        layers.append(layer);remaining.difference_update(layer)
    reviews=[];seen=set()
    for c in o["claims"]:
        fields(c,("left","right","relation"))
        i,k,w=c["left"],c["right"],c["relation"]
        if type(i) is not str or type(k) is not str or i not in windows or k not in windows or i==k or type(w) is not str or w not in ("before","same","after") or (i,k,w) in seen:raise ValueError("invalid or duplicate comparison claim")
        seen.add((i,k,w));r=relations(windows[i],windows[k])
        status="required by dates" if list(r)==[w] else "possible but not required" if w in r else "excluded by dates"
        reviews.append({"left":i,"right":k,"relation":w,"status":status,"matching_witness":r.get(w),"alternative_witnesses":{q:v for q,v in r.items() if q!=w}})
    return {"schema":"rivers.chronology.report.v1","title":o["title"],"source_base64":base64.b64encode(raw).decode(),"source_sha256":sha(raw),"engine_sha256":sha(Path(__file__).read_bytes()),"archivewindow_sha256":sha((ROOT/"upstream/archivewindow.py").read_bytes()),"credit":"Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC","records":list(records.values()),"pairs":pairs,"definite_before_edges":edges,"reading_layers":layers,"claims":reviews}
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
            raw=canonical(analyze(read(a.lesson,65536)))
            with Path(a.report).open("xb") as f:f.write(raw)
            print(sha(raw));return 0
        raw=read(a.report,1048576)
        if sha(raw)!=a.pin:raise ValueError("report pin mismatch")
        obj=json.loads(raw.decode("utf-8"),object_pairs_hook=unique)
        if raw!=canonical(analyze(base64.b64decode(obj["source_base64"],validate=True))):raise ValueError("report replay mismatch")
        print("Verified",a.pin);return 0
    except (ValueError,OSError,KeyError,TypeError,RecursionError) as e:
        print("Chronology Studio:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
