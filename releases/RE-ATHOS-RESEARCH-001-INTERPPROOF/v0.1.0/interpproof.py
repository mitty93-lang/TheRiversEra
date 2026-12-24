"""Exact fictional classroom polynomial interpolation and identity worksheets."""
from fractions import Fraction as F
from pathlib import Path
import argparse,base64,hashlib,json,re,sys
from upstream.matrixlab import reduced
SCHEMA="athos.interpproof.lesson.v1"
ROOT=Path(__file__).resolve().parent
def sha(raw):return hashlib.sha256(raw).hexdigest()
def canonical(o):return (json.dumps(o,sort_keys=True,ensure_ascii=True,separators=(",",":"))+"\n").encode("ascii")
def unique(pairs):
    o={}
    for k,v in pairs:
        if k in o:raise ValueError("duplicate field")
        o[k]=v
    return o
def fields(o,ks):
    if type(o) is not dict or set(o)!=set(ks):raise ValueError("incorrect fields")
def rational(v):
    if type(v) is int:v=str(v)
    if type(v) is not str or not re.fullmatch(r"-?[0-9]{1,3}(?:/[1-9][0-9]?)?",v):raise ValueError("bounded rational required")
    q=F(v)
    if abs(q)>12 or q.denominator>10:raise ValueError("rational outside bound")
    return q
def pair(v):
    if type(v) is not list or len(v)!=2:raise ValueError("expected coordinate and value pair")
    return tuple(map(rational,v))
def evaluate(coeff,x):
    v=F(0)
    for a in reversed(coeff):v=v*x+a
    return v
def solve(nodes):
    n=len(nodes);xs=[x for x,y in nodes]
    if len(set(xs))!=n:raise ValueError("duplicate interpolation nodes")
    columns=[[y for x,y in nodes]]
    for k in range(1,n):
        prev=columns[-1]
        columns.append([(prev[i+1]-prev[i])/(xs[i+k]-xs[i]) for i in range(n-k)])
    newton=[c[0] for c in columns]
    # Convert Newton basis to exact power basis without a matrix inverse.
    p=[F(0)]*n;b=[F(1)]
    for k,co in enumerate(newton):
        for j,v in enumerate(b):p[j]+=co*v
        if k<n-1:
            nxt=[F(0)]*(len(b)+1)
            for j,v in enumerate(b):nxt[j]-=xs[k]*v;nxt[j+1]+=v
            b=nxt
    vandermonde=[[str(x**j) for j in range(n)]+[str(y)] for x,y in nodes]
    proof=reduced(vandermonde)
    if proof["rank"]!=n or proof["pivot_columns_zero_based"]!=list(range(n)) or [F(row[-1]) for row in proof["reduced_row_echelon"]]!=p:raise ValueError("independent matrix identity check failed")
    return p,columns,proof
def analyze(raw):
    if len(raw)>32768:raise ValueError("source over 32 KiB")
    o=json.loads(raw.decode("utf-8"),object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError("invalid number")))
    fields(o,("schema","cases"))
    if o["schema"]!=SCHEMA or type(o["cases"]) is not list or not 1<=len(o["cases"])<=12:raise ValueError("invalid lesson cases")
    rows=[];seen=set()
    for c in o["cases"]:
        fields(c,("id","nodes","checks"))
        ident=c["id"]
        if type(ident) is not str or not re.fullmatch("case-[a-z][a-z0-9-]{0,29}",ident) or ident in seen:raise ValueError("duplicate or invalid case id")
        seen.add(ident)
        if type(c["nodes"]) is not list or not 2<=len(c["nodes"])<=6 or type(c["checks"]) is not list or not 1<=len(c["checks"])<=8:raise ValueError("2–6 nodes and 1–8 checks required")
        nodes=list(map(pair,c["nodes"]));checks=list(map(pair,c["checks"]))
        xs={x for x,y in nodes}
        if len(xs)!=len(nodes) or len(set(x for x,y in checks))!=len(checks) or any(x in xs for x,y in checks):raise ValueError("nodes/check coordinates must be distinct and disjoint")
        p,cols,proof=solve(nodes)
        match=[{"coordinate":str(x),"given":str(y),"computed":str(evaluate(p,x)),"equal":evaluate(p,x)==y,"difference":str(evaluate(p,x)-y)} for x,y in checks]
        lessons=[]
        for i,(x,y) in enumerate(nodes):
            shorter,_,_=solve(nodes[:i]+nodes[i+1:])
            v=evaluate(shorter,x)
            lessons.append({"omitted_coordinate":str(x),"given":str(y),"from_remaining_nodes":str(v),"difference":str(v-y)})
        rows.append({"id":ident,"power_coefficients":list(map(str,p)),"degree":max((i for i,v in enumerate(p) if v),default=None),"divided_difference_columns":[list(map(str,col)) for col in cols],"matrix_certificate":proof,"node_identities":[{"coordinate":str(x),"given":str(y),"computed":str(evaluate(p,x))} for x,y in nodes],"checks":match,"leave_one_out":lessons})
    return {"schema":"athos.interpproof.report.v1","source_sha256":sha(raw),"source_base64":base64.b64encode(raw).decode(),"engine_sha256":sha(Path(__file__).read_bytes()),"matrix_sha256":sha((ROOT/"upstream/matrixlab.py").read_bytes()),"credit":"Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC","cases":rows}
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
    except (ValueError,OSError,KeyError,TypeError,RecursionError,ZeroDivisionError) as e:
        print("InterpProof:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
