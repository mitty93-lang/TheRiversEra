"""Exact worst-state Pauli recovery over unrestricted policy mixtures."""
from fractions import Fraction as F
from itertools import combinations,product
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bellflag import LABELS,q
from bellmix import solve as pair

def solve(s):
    original=pair(s); flags=sorted(s)
    base={a:[q(s[a].get(p,0)) for p in LABELS] for a in flags}
    def name(a):return tuple(LABELS.index(a[f]) for f in flags)
    cand=original["optimized_two_policy"]; t=F(cand["weight_b"])
    best=F(cand["worst"]); selected=[(name(cand["policy_a"]),1-t),(name(cand["policy_b"]),t)]
    axes={}
    for p in product(range(4),repeat=len(flags)):
        d=[sum(base[f][i^x] for f,x in zip(flags,p)) for i in range(4)]
        axes[p]=[d[0]+x for x in d[1:]]
    for a,b,c in combinations(axes,3):
        va,vb,vc=(axes[k] for k in (a,b,c))
        x=[u-v for u,v in zip(vb,va)];y=[u-v for u,v in zip(vc,va)]
        l,m=x[0]-x[1],y[0]-y[1]
        r,s_=x[0]-x[2],y[0]-y[2]
        det=l*s_-r*m
        if not det:continue
        h,k=va[1]-va[0],va[2]-va[0]
        w=(h*s_-k*m)/det; z=(k*l-h*r)/det
        if w<=0 or z<=0 or w+z>=1:continue
        value=va[0]+w*x[0]+z*y[0]
        if value>best: best=value;selected=[(a,1-w-z),(b,w),(c,z)]
    witness=[{"policy":{f:LABELS[k] for f,k in zip(flags,p)},"weight":str(w)} for p,w in selected if w]
    result=[sum(w*axes[p][i] for p,w in selected) for i in range(3)]
    return {"best_deterministic_worst":original["best_deterministic_worst"],
            "best_two_policy_worst":cand["worst"],"best_unrestricted_worst":str(best),
            "axis_fidelities":dict(zip(LABELS[1:],map(str,result))),"witness":witness}
def main():
    try:
        if len(sys.argv)!=2:raise ValueError("supply JSON path")
        with Path(sys.argv[1]).open("rb") as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError("input too large")
        print(json.dumps(solve(json.loads(raw)),indent=2,sort_keys=True));return 0
    except (ValueError,KeyError,TypeError,OSError,RecursionError) as e:
        print(f"bellsimplex: {e}",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
