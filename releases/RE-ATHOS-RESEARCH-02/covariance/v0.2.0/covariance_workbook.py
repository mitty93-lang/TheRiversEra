"""Exact educational covariance propagation for correlated affine outputs."""
import argparse,json,hashlib,re
from pathlib import Path
from fractions import Fraction as F
from variance import fields,rational,evaluate,psd,sqrt_repr,unique
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
def name(x):
    if type(x)is not str or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,49}",x):raise ValueError("invalid name")
    return x
def dot(a,b):return sum((x*y for x,y in zip(a,b)),F(0))
def quadratic(a,c,b):return dot(a,[dot(row,b) for row in c])
def solve(doc):
    fields(doc,"inputs covariance outputs contrasts")
    ins=doc["inputs"];outs=doc["outputs"];contr=doc["contrasts"]
    if type(ins)is not list or not 1<=len(ins)<=24 or type(outs)is not list or not 1<=len(outs)<=24 or type(contr)is not list or len(contr)>24:raise ValueError("bounded inputs, outputs and contrasts required")
    labels=[]
    for x in ins:fields(x,"name value");labels.append(name(x["name"]));rational(x["value"])
    if len(set(labels))!=len(labels):raise ValueError("duplicate input name")
    c=doc["covariance"];n=len(ins)
    if type(c)is not list or len(c)!=n or any(type(r)is not list or len(r)!=n for r in c):raise ValueError("invalid covariance dimensions")
    c=[[rational(x) for x in row] for row in c]
    if any(c[i][j]!=c[j][i] for i in range(n) for j in range(i)):raise ValueError("non-symmetric covariance")
    rank=psd(c);ids=[];coefs=[];vals=[];units=[];reports=[]
    for o in outs:
        fields(o,"name unit offset sensitivity");k=name(o["name"]);s=o["sensitivity"]
        if k in ids or type(s)is not list or len(s)!=n:raise ValueError("duplicate output or sensitivity length")
        native=evaluate({"output_unit":o["unit"],"offset":o["offset"],"covariance":doc["covariance"],"inputs":[{**x,"sensitivity":y} for x,y in zip(ins,s)]})
        ids.append(k);coefs.append(list(map(rational,s)));vals.append(F(native["estimate_exact"]));units.append(o["unit"]);reports.append({"name":k,**native})
    cov=[[quadratic(a,c,b) for b in coefs] for a in coefs];output_rank=psd(cov)
    if output_rank>rank or any(F(r["variance_exact"])!=cov[i][i] for i,r in enumerate(reports)):raise ArithmeticError("propagation certificate mismatch")
    results=[];names=set(ids)
    for q in contr:
        fields(q,"name weights");k=name(q["name"]);w=q["weights"]
        if k in names or type(w)is not dict or not w or not set(w)<=set(ids):raise ValueError("invalid contrast name or weights")
        names.add(k);vec=[rational(w.get(x,"0")) for x in ids];active=[units[i] for i,x in enumerate(vec) if x]
        if not active or len(set(active))!=1:raise ValueError("contrast requires nonzero weights on like units")
        var=quadratic(vec,cov,vec);composed=[dot(vec,[a[j] for a in coefs]) for j in range(n)]
        if var!=quadratic(composed,c,composed):raise ArithmeticError("contrast certificate mismatch")
        results.append({"name":k,"unit":active[0],"estimate_exact":str(dot(vec,vals)),"variance_exact":str(var),"standard_uncertainty":sqrt_repr(var),"composed_sensitivity":[str(x) for x in composed]})
    return {"schema":"athos.covariance-workbook.v2","credit":CREDIT,"input_covariance_rank":rank,"output_covariance_rank":output_rank,"output_names":ids,"outputs":reports,"output_covariance_exact":[list(map(str,r)) for r in cov],"contrasts":results,"scope":"educational affine measurement arithmetic with supplied mathematical covariance; no instrument or physical qualification"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read((1<<20)+1)
        if len(b)>1<<20:raise ValueError("input size limit")
        r=solve(json.loads(b,object_pairs_hook=unique));r["input_sha256"]=hashlib.sha256(b).hexdigest();print(json.dumps(r,indent=2,sort_keys=True));return 0
    except (OSError,ValueError,TypeError,KeyError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":raise SystemExit(main())
