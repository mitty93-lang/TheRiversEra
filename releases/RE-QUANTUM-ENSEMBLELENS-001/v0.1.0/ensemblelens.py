"""Exact abstract one-qubit ensemble decomposition classroom worksheet."""
from fractions import Fraction as F
from pathlib import Path
import argparse,base64,hashlib,json,re,sys
from upstream.measurepath import SINGLE,preparation,stats,parse,canonical,probability
ROOT=Path(__file__).resolve().parent
SCHEMA="rivers.ensemblelens.lesson.v1"
AXES=("X","Y","Z")
STATES=("0","1","+","-","+i","-i")
def sha(b):return hashlib.sha256(b).hexdigest()
def fields(o,keys):
    if type(o) is not dict or set(o)!=set(keys):raise ValueError("unexpected field")
def exact_weight(v):
    x=probability(v)
    if not 0<x<=1 or x.denominator>100:raise ValueError("positive rational weight with denominator <=100 required")
    return x
def analyze(raw):
    if len(raw)>32768:raise ValueError("lesson exceeds 32 KiB")
    o=parse(raw);fields(o,("schema","cases"))
    if o["schema"]!=SCHEMA or type(o["cases"]) is not list or not 1<=len(o["cases"])<=8:raise ValueError("invalid case list")
    rows=[];ids=set()
    for c in o["cases"]:
        fields(c,("id","ensembles"))
        i=c["id"]
        if type(i) is not str or not re.fullmatch("case-[a-z][a-z0-9-]{0,29}",i) or i in ids:raise ValueError("invalid or duplicate case id")
        ids.add(i)
        if type(c["ensembles"]) is not list or not 2<=len(c["ensembles"])<=6:raise ValueError("2–6 ensembles required")
        ensembles=[];seen=set()
        for e in c["ensembles"]:
            fields(e,("id","components"))
            n=e["id"]
            if type(n) is not str or not re.fullmatch("ensemble-[a-z][a-z0-9-]{0,23}",n) or n in seen:raise ValueError("invalid or duplicate ensemble id")
            seen.add(n)
            if type(e["components"]) is not list or not 1<=len(e["components"])<=6:raise ValueError("1–6 components")
            weights={}
            for comp in e["components"]:
                fields(comp,("state","weight"));k=comp["state"]
                if type(k) is not str or k not in STATES or k in weights:raise ValueError("invalid or duplicate state")
                weights[k]=exact_weight(comp["weight"])
            if sum(weights.values(),F(0))!=1:raise ValueError("weights must sum to one")
            rho=preparation([{"product":[k],"weight":str(w)} for k,w in weights.items()],1)
            native=stats(rho,AXES);marginal={}
            labelled=[]
            for k,w in weights.items():
                st=stats(SINGLE[k],AXES)
                labelled.append({"state":k,"weight":str(w),"conditional_plus":{a:str((1+F(st["expectations"][a]))/2) for a in AXES}})
            for a in AXES:
                p=(1+F(native["expectations"][a]))/2
                q=sum((F(row["weight"])*F(row["conditional_plus"][a]) for row in labelled),F(0))
                if p!=q:raise ValueError("mixture probability identity failed")
                marginal[a]={"plus":str(p),"minus":str(1-p)}
            ensembles.append({"id":n,"weights":{k:str(weights.get(k,F(0))) for k in STATES},"density_matrix":native["density_matrix"],"purity":native["purity"],"bloch":native["expectations"],"unlabelled_probabilities":marginal,"labelled_component_statistics":labelled})
        pairs=[]
        for j,a in enumerate(ensembles):
            for b in ensembles[j+1:]:
                classical=sum((abs(F(a["weights"][k])-F(b["weights"][k])) for k in STATES),F(0))/2
                delta={axis:F(b["bloch"][axis])-F(a["bloch"][axis]) for axis in AXES}
                d2=sum((x*x for x in delta.values()),F(0))/4
                equal=a["density_matrix"]==b["density_matrix"]
                if equal!=(d2==0):raise ValueError("density equivalence disagreement")
                pairs.append({"left":a["id"],"right":b["id"],"same_named_decomposition":classical==0,"same_density_matrix":equal,"named_weight_total_variation":str(classical),"density_trace_distance_squared":str(d2),"right_minus_left_plus_probabilities":{axis:str(delta[axis]/2) for axis in AXES}})
        rows.append({"id":i,"ensembles":ensembles,"pairs":pairs})
    return {"schema":"rivers.ensemblelens.report.v1","source_base64":base64.b64encode(raw).decode(),"source_sha256":sha(raw),"engine_sha256":sha(Path(__file__).read_bytes()),"measurepath_sha256":sha((ROOT/"upstream/measurepath.py").read_bytes()),"credit":"Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC","cases":rows}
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
        o=parse(raw)
        if raw!=canonical(analyze(base64.b64decode(o["source_base64"],validate=True))):raise ValueError("report replay mismatch")
        print("Verified",a.pin);return 0
    except (ValueError,OSError,KeyError,TypeError,RecursionError,ZeroDivisionError) as e:
        print("EnsembleLens:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
