"""Exact sampled quadrature and classroom convergence workbench."""
import argparse,json,sys
from fractions import Fraction as F
from pathlib import Path
from area import evaluate
from refineorder import assess

def rational(v):
    if type(v) not in (str,int) or len(str(v))>32: raise ValueError("expected exact number")
    x=F(v)
    if abs(x)>10**6 or x.denominator>10**9: raise ValueError("number outside workbook bounds")
    return x

def poly(c,x):
    total=F(0)
    for a in reversed(c): total=total*x+a
    return total

def study(d):
    if set(d)!={"coefficients","start","end","panels","relative_slack"}: raise ValueError("invalid study fields")
    c=d["coefficients"]
    if not isinstance(c,list) or not 1<=len(c)<=5: raise ValueError("polynomial degree at most 4")
    c=list(map(rational,c)); a,b=map(rational,[d["start"],d["end"]]); p=d["panels"]
    if a>=b or not isinstance(p,list) or not 3<=len(p)<=12 or any(type(n) is not int or n<2 or n>998 or n%2 for n in p) or any(x>=y for x,y in zip(p,p[1:])): raise ValueError("increasing even panel counts 2–998 required")
    slack=rational(d["relative_slack"])
    if not 0<=slack<1: raise ValueError("slack must be in [0,1)")
    reference=sum((v*(b**(i+1)-a**(i+1))/(i+1) for i,v in enumerate(c)),F(0))
    rows=[]
    for n in p:
        h=(b-a)/n
        samples=[[str(a+h*i),str(poly(c,a+h*i))] for i in range(n+1)]
        report=evaluate({"samples":samples})
        linear,mixed=map(F,[report["linear_area"],report["mixed_area"]])
        rows.append({"panels":n,"h":str(h),"linear":str(linear),"mixed":str(mixed),"linear_error":str(abs(linear-reference)),"mixed_error":str(abs(mixed-reference))})
    result={}
    for k,order in [("linear",2),("mixed",4)]:
        series={"reference":str(reference),"expected_order":order,"relative_slack":str(slack),"levels":[{"h":r["h"],"approx":r[k]} for r in rows]}
        result[k]=assess(series)
    return {"reference":str(reference),"levels":rows,"convergence":result}

def execute(d):
    if not isinstance(d,dict) or set(d)!={"sampled","refinement","polynomial_studies"}: raise ValueError("expected sampled, refinement, polynomial_studies")
    if not all(isinstance(d[k],list) for k in d) or sum(map(len,d.values())) not in range(1,33): raise ValueError("1–32 worksheet jobs required")
    return {"sampled":[evaluate(x) for x in d["sampled"]],"refinement":[assess(x) for x in d["refinement"]],"polynomial_studies":[study(x) for x in d["polynomial_studies"]]}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("workbook",type=Path)
    a=p.parse_args()
    try:
        with a.workbook.open("rb") as f: raw=f.read(524289)
        if len(raw)>524288: raise ValueError("workbook exceeds 512 KiB")
        report=execute(json.loads(raw))
        print(json.dumps(report,indent=2,sort_keys=True))
    except (OSError,ValueError,TypeError,KeyError,ZeroDivisionError,OverflowError,RecursionError) as e:
        p.exit(2,f"workbook error: {e}\n")
if __name__=="__main__": main()
