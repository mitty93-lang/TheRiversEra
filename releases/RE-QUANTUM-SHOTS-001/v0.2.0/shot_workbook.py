"""Classroom joint-confidence bounds for separate synthetic Pauli count worksheets."""
import argparse,json,re
from fractions import Fraction as F
from pathlib import Path
from math import comb
from paulishot import interval,inv

def solve(d):
    if not isinstance(d,dict) or set(d)!={"confidence","studies"}:raise ValueError("expected confidence and studies")
    confidence=inv["prob"](d["confidence"]); cases=d["studies"]
    if not 0<confidence<1 or not isinstance(cases,list) or not 1<=len(cases)<=16:raise ValueError("1–16 studies and confidence in (0,1) required")
    names=[];count=0
    for x in cases:
        if not isinstance(x,dict) or set(x)!={"name","shots"} or not isinstance(x["name"],str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,39}",x["name"]) or x["name"] in names:raise ValueError("invalid or duplicate study name")
        names.append(x["name"]);s=x["shots"]
        if not isinstance(s,dict) or not set(s)<=set("XYZ"):raise ValueError("invalid axis map")
        count+=len(s)
        for v in s.values():
            if not isinstance(v,list) or len(v)!=2 or any(type(i) is not int for i in v) or not 0<=v[0]<=v[1]<=120 or not v[1]:raise ValueError("axis counts must be [successes,total], 1–120 shots")
    tail=(1-confidence)/(2*count) if count else None
    reports=[]
    for x in cases:
        bounds={k:list(map(str,interval(*v,tail))) for k,v in sorted(x["shots"].items())}
        poly=inv["bounds"](bounds)
        if poly["feasible"]:
            i=poly["probabilities"]["I"]
            poly["average_fidelity"]=[str((1+2*F(i[k]["value"]))/3) for k in ("minimum","maximum")]
        reports.append({"name":x["name"],"axis_intervals":bounds,"channel":poly})
    comparisons=[]
    for j,a in enumerate(reports):
        for b in reports[j+1:]:
            p,q=a["channel"],b["channel"]
            if not p["feasible"] or not q["feasible"]:
                comparisons.append({"a":a["name"],"b":b["name"],"status":"inconsistent_model","difference":None});continue
            lo,hi=map(F,p["average_fidelity"]);l,h=map(F,q["average_fidelity"])
            lower,upper=lo-h,hi-l
            status="a_higher" if lower>0 else "b_higher" if upper<0 else "order_unresolved"
            comparisons.append({"a":a["name"],"b":b["name"],"status":status,"difference":[str(lower),str(upper)]})
    return {"family_confidence":str(confidence),"observed_axes":count,"tail_budget":str(tail) if tail else None,"studies":reports,"comparisons":comparisons}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("workbook",type=Path);a=p.parse_args()
    try:
        with a.workbook.open("rb") as f:raw=f.read(32769)
        if len(raw)>32768:raise ValueError("workbook exceeds 32 KiB")
        print(json.dumps(solve(json.loads(raw)),indent=2,sort_keys=True))
    except (ValueError,TypeError,KeyError,OSError,RecursionError,ZeroDivisionError) as e:p.exit(2,f"workbook error: {e}\n")
if __name__=="__main__":main()
