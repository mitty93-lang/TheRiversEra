"""Sharp expectation bounds on explicit finite support with a fixed mean."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cubicorbit import q,solve as risk

def solve(s):
    if set(s)!={"model","support","mean"}:raise ValueError("expected model, support and mean")
    x=tuple(sorted(map(q,s["support"]))); m=q(s["mean"])
    if not 1<=len(x)<=24 or len(set(x))!=len(x) or not x[0]<=m<=x[-1]:
        raise ValueError("support must be distinct and bracket the mean")
    model=s["model"]; l,h=map(q,model["interval"])
    if not l<=x[0]<=x[-1]<=h:raise ValueError("support outside validated interval")
    coeffs=tuple(map(F,risk(dict(model,depth=0))["risk_polynomial"]))
    def f(a):return sum((u*a**i for i,u in enumerate(coeffs)),F(0))
    vals={p:f(p) for p in x}
    candidates=[(vals[m],((m,F(1)),))] if m in vals else []
    for a,b in combinations(x,2):
        if a<m<b:
            w=(b-m)/(b-a)
            candidates.append((w*vals[a]+(1-w)*vals[b],((a,w),(b,1-w))))
    def encode(row):return {"expected_risk":str(row[0]),"weights":[[str(p),str(w)] for p,w in row[1]]}
    return {"minimum":encode(min(candidates)),"maximum":encode(max(candidates)),
            "mean":str(m),"risk_at_mean":str(f(m)),"support_risks":{str(p):str(v) for p,v in vals.items()}}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError("supply JSON path")
        with Path(sys.argv[1]).open("rb") as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError("input too large")
        print(json.dumps(solve(json.loads(raw)),indent=2,sort_keys=True));return 0
    except (ValueError,KeyError,TypeError,OSError,RecursionError) as e:
        print(f"orbitmomentlaw: {e}",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
