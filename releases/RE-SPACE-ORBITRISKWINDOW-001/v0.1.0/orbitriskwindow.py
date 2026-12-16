"""Partition fixed-law orbital parameter windows by an exact risk tolerance."""
from fractions import Fraction as F
from pathlib import Path
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cubicorbit import controls,cut,integer,q,solve as model


def solve(case):
    if not isinstance(case,dict) or "depth" not in case:raise ValueError("provide a model and depth")
    depth=integer(case["depth"],0,10)
    data=model(dict(case,depth=0))
    expr=tuple(map(F,data["risk_polynomial"]))
    lo,hi=map(q,case["interval"])
    tol=q(case["risk_limit"])
    shift=list(expr);shift[0]-=tol
    cells=[];equal=set()
    def visit(a,b,coefs,remaining):
        if coefs[0]==0:equal.add(a)
        if coefs[-1]==0:equal.add(b)
        if max(coefs)<=0:
            status="within_tolerance"
        elif min(coefs)>0:
            status="above_tolerance"
        elif not remaining or a==b:
            status="unresolved"
        else:
            left,right=cut(coefs); mid=(a+b)/2
            visit(a,mid,left,remaining-1)
            visit(mid,b,right,remaining-1)
            return
        cells.append((a,b,status,min(coefs)+tol,max(coefs)+tol))
    visit(lo,hi,controls(shift,lo,hi),depth)
    widths={s:sum((b-a for a,b,x,_,_ in cells if x==s),F(0))
            for s in ("within_tolerance","above_tolerance","unresolved")}
    if sum(widths.values())!=hi-lo:
        raise ArithmeticError("partition coverage mismatch")
    possible=widths["within_tolerance"]+widths["unresolved"]
    return {"risk_limit":str(tol),"risk_polynomial":[str(c) for c in expr],
            "interval":[str(lo),str(hi)],
            "within_tolerance_length_enclosure":[str(widths["within_tolerance"]),str(possible)],
            "unresolved_length":str(widths["unresolved"]),
            "verified_sampled_equalities":[str(v) for v in sorted(equal)],
            "partition":[{"parameter_interval":[str(a),str(b)],"status":state,
                          "risk_enclosure":[str(max(F(0),p)),str(min(F(1),r))]}
                         for a,b,state,p,r in cells]}


def main():
    try:
        if len(sys.argv)!=2:raise ValueError("provide JSON path")
        with Path(sys.argv[1]).open("rb") as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError("input too large")
        print(json.dumps(solve(json.loads(raw)),sort_keys=True,indent=2));return 0
    except (ValueError,OSError,RecursionError) as e:
        print(f"orbitriskwindow: {e}",file=sys.stderr);return 2

if __name__=="__main__":raise SystemExit(main())
