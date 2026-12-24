"""MeasurePath Studio: exact educational one/two-qubit measurement paths."""
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import argparse,base64,hashlib,json,os,re,sys,tempfile
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | The Rivers Era"
MAX_INPUT=32768;MAX_OUTPUT=8*1024*1024
PARENTS={"StateRelay-Workbook-v0.2.0":"d6ad293c40817df246143aaf7893c7764ebebd999298e37c502b22309cfe9f4a","PauliShot-Confidence-Workbook-v0.2.0":"615d10c21d474c7a71f23ef406dd86753f156972d218e483c44e671073a844ac"}
@dataclass(frozen=True)
class C:
    r:F=F(0)
    i:F=F(0)
    def __add__(self,b):
        b=c(b);return C(self.r+b.r,self.i+b.i)
    __radd__=__add__
    def __neg__(self):return C(-self.r,-self.i)
    def __sub__(self,b):return self+-c(b)
    def __mul__(self,b):
        b=c(b);return C(self.r*b.r-self.i*b.i,self.r*b.i+self.i*b.r)
    __rmul__=__mul__
    def conj(self):return C(self.r,-self.i)
def c(x):return x if isinstance(x,C) else C(F(x))
def mat(rows):return tuple(tuple(c(x) for x in a) for a in rows)
ZERO=C();I=C(F(0),F(1))
PAULI={"I":mat([[1,0],[0,1]]),"X":mat([[0,1],[1,0]]),"Y":mat([[0,-I],[I,0]]),"Z":mat([[1,0],[0,-1]])}
GATES={**PAULI,"H":mat([[1,1],[1,-1]]),"S":mat([[1,0],[0,I]])}
def eye(n):return mat([[int(i==j) for j in range(n)] for i in range(n)])
def mul(a,b):return tuple(tuple(sum((a[i][k]*b[k][j] for k in range(len(b))),ZERO) for j in range(len(b[0]))) for i in range(len(a)))
def adj(a):return tuple(tuple(a[j][i].conj() for j in range(len(a))) for i in range(len(a[0])))
def scale(a,s):return tuple(tuple(x*s for x in row) for row in a)
def add(a,b):return tuple(tuple(x+y for x,y in zip(row1,row2)) for row1,row2 in zip(a,b))
def tensor(a,b):return tuple(tuple(a[i//len(b)][j//len(b[0])]*b[i%len(b)][j%len(b[0])] for j in range(len(a[0])*len(b[0]))) for i in range(len(a)*len(b)))
def trace(a):
    x=sum((a[i][i] for i in range(len(a))),ZERO)
    if x.i:raise ValueError("non-real trace")
    return x.r
def outer(v):return tuple(tuple(x*y.conj() for y in v) for x in v)
def transform(rho,u,normalization=F(1)):return scale(mul(mul(u,rho),adj(u)),normalization)
def observable(word):
    out=PAULI[word[0]]
    for a in word[1:]:out=tensor(out,PAULI[a])
    return out
def probability(x):
    if type(x) is int:return F(x)
    if type(x) is str and re.fullmatch(r"[0-9]{1,6}(?:/[1-9][0-9]{0,5})?",x):return F(x)
    raise ValueError("probabilities must be bounded nonnegative rational integers/strings")
SINGLE={
 "0":mat([[1,0],[0,0]]),"1":mat([[0,0],[0,1]]),
 "+":scale(mat([[1,1],[1,1]]),F(1,2)),"-":scale(mat([[1,-1],[-1,1]]),F(1,2)),
 "+i":scale(mat([[1,-I],[I,1]]),F(1,2)),"-i":scale(mat([[1,I],[-I,1]]),F(1,2)),
}
BELLS={"phi+":(0,3,1),"phi-":(0,3,-1),"psi+":(1,2,1),"psi-":(1,2,-1)}
def prep_component(x,n):
    if type(x) is not dict:raise ValueError("invalid preparation component")
    if set(x)=={"product","weight"}:
        a=x["product"]
        if type(a) is not list or len(a)!=n or any(type(k) is not str or k not in SINGLE for k in a):raise ValueError("invalid product state")
        rho=SINGLE[a[0]]
        for k in a[1:]:rho=tensor(rho,SINGLE[k])
    elif set(x)=={"bell","weight"} and n==2 and type(x["bell"]) is str and x["bell"] in BELLS:
        i,j,sgn=BELLS[x["bell"]];v=[ZERO]*4;v[i]=c(1);v[j]=c(sgn);rho=scale(outer(v),F(1,2))
    else:raise ValueError("choose product or named Bell state")
    w=probability(x["weight"])
    if not 0<w<=1:raise ValueError("mixture weight out of bounds")
    return w,rho
def preparation(rows,n):
    if type(rows) is not list or not 1<=len(rows)<=8:raise ValueError("choose 1–8 preparation components")
    rho=scale(eye(1<<n),0);total=F(0)
    for x in rows:
        w,r=prep_component(x,n);rho=add(rho,scale(r,w));total+=w
    if total!=1:raise ValueError("mixture weights must sum exactly to one")
    return rho
def gate_matrix(op,n):
    g=op["gate"]
    if g=="CNOT":
        a,b=op["control"],op["target"];N=1<<n;rows=[[0]*N for _ in range(N)]
        for j in range(N):
            i=j^((1<<(n-1-b)) if j&(1<<(n-1-a)) else 0);rows[i][j]=1
        return mat(rows),F(1)
    q=op["qubit"];u=GATES[g]
    out=u if q==0 else PAULI["I"]
    if n==2:out=tensor(out,u if q==1 else PAULI["I"])
    return out,F(1,2) if g=="H" else F(1)
def label_ok(v):return type(v) is str and bool(re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,31}",v))
def word_ok(v,n):return type(v) is str and len(v)==n and all(x in PAULI for x in v) and any(x!="I" for x in v)
def validate(v):
    if type(v) is not dict or set(v)!={"schema","qubits","preparation","plans","observables"} or v["schema"]!="measurepath.study.v1" or type(v["qubits"]) is not int or v["qubits"] not in (1,2):raise ValueError("invalid study fields")
    n=v["qubits"];rho=preparation(v["preparation"],n)
    obs=v["observables"]
    if type(obs) is not list or not 1<=len(obs)<=15 or not all(word_ok(w,n) for w in obs) or len(set(obs))!=len(obs):raise ValueError("invalid observables")
    plans=v["plans"]
    if type(plans) is not list or not 1<=len(plans)<=8:raise ValueError("choose 1–8 plans")
    names=set()
    for p in plans:
        if type(p) is not dict or set(p)!={"name","operations","postselect"} or not label_ok(p["name"]) or p["name"] in names:raise ValueError("invalid/duplicate plan name")
        names.add(p["name"]);ops=p["operations"];seen=set()
        if type(ops) is not list or not 1<=len(ops)<=12:raise ValueError("choose 1–12 operations")
        for op in ops:
            if type(op) is not dict:raise ValueError("invalid operation")
            if "measure" in op:
                if set(op)!={"measure","label"} or not word_ok(op["measure"],n) or not label_ok(op["label"]) or op["label"] in seen:raise ValueError("invalid/duplicate measurement")
                seen.add(op["label"])
            elif op.get("gate")=="CNOT":
                if set(op)!={"gate","control","target"} or n!=2 or any(type(op[k]) is not int or not 0<=op[k]<n for k in ("control","target")) or op["control"]==op["target"]:raise ValueError("invalid CNOT")
            else:
                if set(op)!={"gate","qubit"} or type(op["gate"]) is not str or op["gate"] not in GATES or type(op["qubit"]) is not int or not 0<=op["qubit"]<n:raise ValueError("invalid gate")
        if not 1<=len(seen)<=6:raise ValueError("choose 1–6 measurements per plan")
        post=p["postselect"]
        if type(post) is not dict or any(k not in seen or type(x) is not int or x not in (-1,1) for k,x in post.items()):raise ValueError("invalid postselection")
    return n,rho
def q(x):return str(x)
def serialized(rho):return [[[q(x.r),q(x.i)] for x in row] for row in rho]
def stats(rho,obs):
    return {"density_matrix":serialized(rho),"purity":q(trace(mul(rho,rho))),"expectations":{w:q(trace(mul(rho,observable(w)))) for w in obs}}
def run_plan(n,rho,plan,obs):
    branches=[({},rho)];labels=[]
    for op in plan["operations"]:
        if "measure" in op:
            labels.append(op["label"]);P=observable(op["measure"]);new=[]
            for record,state in branches:
                for outcome in (1,-1):
                    M=scale(add(eye(1<<n),scale(P,outcome)),F(1,2))
                    result=transform(state,M);weight=trace(result)
                    if weight<0:raise ValueError("negative branch")
                    # Zero-probability leaves stay explicit, but no normalized state is invented.
                    new.append(({**record,op["label"]:outcome},result))
            branches=new
        else:
            U,norm=gate_matrix(op,n);branches=[(k,transform(r,U,norm)) for k,r in branches]
    total=scale(eye(1<<n),0);selected=scale(eye(1<<n),0);results=[]
    marg={k:{"+1":F(0),"-1":F(0)} for k in labels}
    for record,r in branches:
        p=trace(r);total=add(total,r)
        if all(record[k]==v for k,v in plan["postselect"].items()):selected=add(selected,r)
        for k,v in record.items():marg[k]["+1" if v==1 else "-1"]+=p
        results.append({"record":record,"probability":q(p),"conditional":stats(scale(r,1/p),obs) if p else None})
    if trace(total)!=1:raise ValueError("branch probability not conserved")
    mass=trace(selected)
    return {"name":plan["name"],"measurement_order":labels,"branches":results,"marginals":{k:{v:q(x) for v,x in p.items()} for k,p in marg.items()},"nonselective":stats(total,obs),"postselection":{"condition":plan["postselect"],"probability":q(mass),"conditional":stats(scale(selected,1/mass),obs) if mass else None}}
def evaluate(v):
    n,rho=validate(v);reports=[run_plan(n,rho,p,v["observables"]) for p in v["plans"]]
    # Exact comparison of final observable changes and declared retention probability; no physical claims.
    base=reports[0]
    cmp=[{"reference":base["name"],"plan":p["name"],"unconditioned_expectation_delta":{w:q(F(p["nonselective"]["expectations"][w])-F(base["nonselective"]["expectations"][w])) for w in v["observables"]},"postselection_probability_delta":q(F(p["postselection"]["probability"])-F(base["postselection"]["probability"]))} for p in reports[1:]]
    return {"schema":"measurepath.report.v1","credit":CREDIT,"study":v,"initial":stats(rho,v["observables"]),"plans":reports,"comparison":cmp}
def canonical(x):return (json.dumps(x,ensure_ascii=True,sort_keys=True,separators=(",",":"))+"\n").encode("ascii")
def digest(b):return hashlib.sha256(b).hexdigest()
def parse(raw):
    def pairs(xs):
        d={}
        for k,v in xs:
            if k in d:raise ValueError("duplicate JSON field")
            d[k]=v
        return d
    return json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,parse_constant=lambda s:(_ for _ in ()).throw(ValueError("nonfinite JSON")))
def read(path,limit):
    if not path.is_file() or path.is_symlink():raise ValueError("regular local input required")
    with path.open("rb") as f:b=f.read(limit+1)
    if len(b)>limit:raise ValueError("input too large")
    return b
def write(path,b):
    if path.exists() or path.is_symlink() or path.suffix!=".json" or not path.parent.is_dir():raise ValueError("fresh .json output required")
    if len(b)>MAX_OUTPUT:raise ValueError("report too large")
    with tempfile.TemporaryDirectory(dir=path.parent) as td:
        p=Path(td)/"report"
        with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
        p.chmod(0o600);os.link(p,path)
def build_report(raw):
    v=parse(raw);r=evaluate(v);r["input_sha256"]=digest(raw);r["input_base64"]=base64.b64encode(raw).decode("ascii");r["engine_sha256"]=digest(Path(__file__).read_bytes());r["lineage"]=PARENTS;return r
def load_verified(path,pin):
    raw=read(path,MAX_OUTPUT)
    if not re.fullmatch("[0-9a-f]{64}",pin) or digest(raw)!=pin:raise ValueError("report pin mismatch")
    r=parse(raw)
    if type(r) is not dict or type(r.get("input_base64")) is not str:raise ValueError("malformed report")
    inp=base64.b64decode(r["input_base64"],validate=True)
    if len(inp)>MAX_INPUT or canonical(build_report(inp))!=raw:raise ValueError("report replay mismatch")
    return r
def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest="command",required=True);run=s.add_parser("study");run.add_argument("input",type=Path);run.add_argument("output",type=Path)
    for command in ("verify","show"):
        v=s.add_parser(command);v.add_argument("report",type=Path);v.add_argument("pin")
    a=p.parse_args(argv)
    try:
        if a.command=="study":
            body=canonical(build_report(read(a.input,MAX_INPUT)));write(a.output,body);r=parse(body);print(json.dumps({"report_sha256":digest(body),"plans":len(r["plans"]),"credit":CREDIT}));return 0
        r=load_verified(a.report,a.pin)
        if a.command=="verify":print(json.dumps({"verified":True,"report_sha256":a.pin,"credit":CREDIT}));return 0
        print(CREDIT);print("Initial expectations:",r["initial"]["expectations"])
        for plan in r["plans"]:
            print("\n"+plan["name"]+" — order: "+", ".join(plan["measurement_order"]))
            for branch in plan["branches"]:
                print("  "+", ".join(k+":"+str(v) for k,v in branch["record"].items())+" → "+branch["probability"])
            print("  Nonselective expectations:",plan["nonselective"]["expectations"],"purity:",plan["nonselective"]["purity"])
            post=plan["postselection"];print("  Retained mass:",post["probability"],"condition:",post["condition"])
            if post["conditional"] is not None:print("  Conditional expectations:",post["conditional"]["expectations"])
        return 0
    except (ValueError,OSError,KeyError,TypeError,UnicodeError,RecursionError,ZeroDivisionError) as e:print(str(e),file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
