"""Abstract classroom Ferrers diagrams, conjugation and diagonal hooks."""
from pathlib import Path
import argparse,base64,hashlib,json,re,sys
from upstream.partitionwitness import audit
ROOT=Path(__file__).resolve().parent
SCHEMA="athos.ferrers.lesson.v1"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def canonical(o):return (json.dumps(o,sort_keys=True,ensure_ascii=True,separators=(",",":"))+"\n").encode("ascii")
def unique(pairs):
    o={}
    for k,v in pairs:
        if k in o:raise ValueError("duplicate field")
        o[k]=v
    return o
def fields(o,ks):
    if type(o) is not dict or set(o)!=set(ks):raise ValueError("unexpected or missing fields")
def parts(n,limit):
    if n==0:yield ();return
    for k in range(min(n,limit),1-1,-1):
        for rest in parts(n-k,k):yield (k,)+rest
def transpose(p):return tuple(sum(v>=j for v in p) for j in range(1,(p[0] if p else 0)+1))
def square(p):return sum(v>=i for i,v in enumerate(p,1))
def odd_hooks(p):
    if p!=transpose(p):raise ValueError("self-conjugate diagram required")
    return [2*(p[i]-i-1)+1 for i in range(square(p))]
def cell_rows(p):return ["#"*v for v in p]
def analyze(raw):
    if len(raw)>32768:raise ValueError("lesson exceeds 32 KiB")
    o=json.loads(raw.decode("utf-8"),object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError("invalid number")))
    fields(o,("schema","cases"))
    if o["schema"]!=SCHEMA or type(o["cases"]) is not list or not 1<=len(o["cases"])<=8:raise ValueError("invalid lesson list")
    result=[];seen=set()
    for c in o["cases"]:
        fields(c,("id","total","max_rows","max_columns"))
        i=c["id"];n=c["total"];r=c["max_rows"];w=c["max_columns"]
        if type(i) is not str or not re.fullmatch("case-[a-z][a-z0-9-]{0,29}",i) or i in seen:raise ValueError("invalid/duplicate case id")
        seen.add(i)
        if type(n) is not int or not 0<=n<=16 or any(type(v) is not int or not 1<=v<=16 for v in (r,w)):raise ValueError("total 0–16; positive row/column caps 1–16")
        all_parts=list(parts(n,n));native=audit({"total":n,"parts":list(range(1,max(1,n)+1)),"distinct":False})["count"]
        if native!=len(all_parts):raise ValueError("native unrestricted count disagreement")
        bounded=[p for p in all_parts if len(p)<=r and (not p or p[0]<=w)]
        opposite={p for p in all_parts if len(p)<=w and (not p or p[0]<=r)}
        if {transpose(p) for p in bounded}!=opposite:raise ValueError("rectangle conjugation check failed")
        selfconj=[p for p in all_parts if p==transpose(p)]
        odd_native=audit({"total":n,"parts":list(range(1,max(1,n)+1,2)),"distinct":True})["count"]
        hooks=[odd_hooks(p) for p in selfconj]
        if odd_native!=len(selfconj) or len({tuple(h) for h in hooks})!=len(hooks) or any(sum(h)!=n or any(x<=0 or x%2!=1 for x in h) or len(set(h))!=len(h) for h in hooks):raise ValueError("self-conjugation identity failure")
        distribution={}
        for p in bounded:
            k=str(square(p));distribution[k]=distribution.get(k,0)+1
        result.append({"id":i,"total":n,"rectangle":[r,w],"unrestricted_count":native,"rectangle_count":len(bounded),"transpose_rectangle_count":len(opposite),"durfee_square_distribution":distribution,"diagrams":[{"parts":list(p),"rows":cell_rows(p),"conjugate":list(transpose(p)),"conjugate_rows":cell_rows(transpose(p)),"durfee_square":square(p)} for p in bounded],"unrestricted_self_conjugates":[{"parts":list(p),"diagonal_hooks":h} for p,h in zip(selfconj,hooks)],"distinct_odd_partition_count":odd_native})
    return {"schema":"athos.ferrers.report.v1","source_base64":base64.b64encode(raw).decode(),"source_sha256":sha(raw),"engine_sha256":sha(Path(__file__).read_bytes()),"partitionwitness_sha256":sha((ROOT/"upstream/partitionwitness.py").read_bytes()),"credit":"Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC","cases":result}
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
        obj=json.loads(raw.decode("utf-8"),object_pairs_hook=unique)
        if raw!=canonical(analyze(base64.b64decode(obj["source_base64"],validate=True))):raise ValueError("report replay mismatch")
        print("Verified",a.pin);return 0
    except (ValueError,OSError,KeyError,TypeError,RecursionError) as e:
        print("Ferrers Studio:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
