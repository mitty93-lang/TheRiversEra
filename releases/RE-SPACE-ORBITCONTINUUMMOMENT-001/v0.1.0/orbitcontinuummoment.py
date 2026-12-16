"""Sharp expected cubic shortfall risk over all unit-interval parameter laws."""
from fractions import Fraction as F
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cubicorbit import solve as risk,q

def solve(s):
    m,v=q(s["mean"]),q(s["second_moment"])
    if not 0<=m<=1 or not m*m<=v<=m: raise ValueError("infeasible unit interval moments")
    model=s["model"]
    if tuple(map(q,model["interval"]))!=(0,1): raise ValueError("requires a law valid on the full unit interval")
    coeffs=list(map(F,risk(dict(model,depth=0))["risk_polynomial"]))
    if m in (0,1):
        laws=[[(m,F(1))]]*2
    else:
        a=v/m; b=(m-v)/(1-m)
        r=m/a; t=(m-b)/(1-b)
        laws=[[(F(0),1-r),(a,r)],[(b,1-t),(F(1),t)]]
    def render(repr_):
        law=[(x,w) for x,w in repr_ if w]
        m3=sum(x**3*w for x,w in law)
        value=coeffs[0]+coeffs[1]*m+coeffs[2]*v+coeffs[3]*m3
        return value,dict(risk=str(value),third_moment=str(m3),law=[[str(x),str(w)] for x,w in law])
    a,b=map(render,laws)
    low,high=(a,b) if a[0]<=b[0] else (b,a)
    return {"mean":str(m),"second_moment":str(v),"risk_polynomial":list(map(str,coeffs)),
            "third_moment_interval":[a[1]["third_moment"],b[1]["third_moment"]],
            "minimum":low[1],"maximum":high[1]}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError("supply JSON path")
        with Path(sys.argv[1]).open("rb") as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError("input too large")
        print(json.dumps(solve(json.loads(raw)),indent=2,sort_keys=True));return 0
    except (ValueError,KeyError,TypeError,OSError,RecursionError) as e:
        print(f"orbitcontinuummoment: {e}",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
