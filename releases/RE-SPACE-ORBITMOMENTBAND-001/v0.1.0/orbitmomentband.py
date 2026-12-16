"""Sharp first-shortfall expectation over a finite law with an interval mean."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cubicorbit import q,solve as model_risk

def solve(s):
    model=s["model"]; points=sorted(map(q,s["support"])); mlo,mhi=map(q,s["mean_band"]); v=q(s["second_moment"])
    lo,hi=map(q,model["interval"])
    if not 1<=len(points)<=24 or len(set(points))!=len(points) or not lo<=points[0]<=points[-1]<=hi:
        raise ValueError("invalid finite support")
    if not 0<=mlo<=mhi<=1 or not 0<=v<=1:raise ValueError("invalid moments")
    coeffs=list(map(F,model_risk(dict(model,depth=0))["risk_polynomial"]))
    risks={x:sum(c*x**i for i,c in enumerate(coeffs)) for x in points}
    solutions=[]
    def add(xs,ws):
        m=sum(x*w for x,w in zip(xs,ws))
        if min(ws)<0 or not mlo<=m<=mhi or sum(ws)!=1 or sum(x*x*w for x,w in zip(xs,ws))!=v:return
        law=tuple((x,w) for x,w in zip(xs,ws) if w)
        value=sum(risks[x]*w for x,w in law)
        solutions.append((value,m,law))
    for x in points:add((x,),(F(1),))
    for x,y in combinations(points,2):
        t=(y*y-v)/(y*y-x*x);add((x,y),(t,1-t))
    for xs in combinations(points,3):
        for m in {mlo,mhi}:
            w=[]
            for x in xs:
                y,z=[p for p in xs if p!=x]
                w.append((v-(y+z)*m+y*z)/((x-y)*(x-z)))
            add(xs,w)
    if not solutions:return {"status":"infeasible_for_declared_support"}
    def pack(row):
        f,m,law=row
        return {"risk":str(f),"mean":str(m),"placement":"active_bound" if m in (mlo,mhi) else "strict_interior",
                "weights":[[str(x),str(w)] for x,w in law]}
    return {"status":"attained","minimum":pack(min(solutions)),"maximum":pack(max(solutions)),
            "mean_band":[str(mlo),str(mhi)],"second_moment":str(v)}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError("supply JSON path")
        with Path(sys.argv[1]).open("rb") as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError("input too large")
        print(json.dumps(solve(json.loads(raw)),indent=2,sort_keys=True));return 0
    except (ValueError,KeyError,TypeError,OSError,RecursionError) as e:
        print(f"orbitmomentband: {e}",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
