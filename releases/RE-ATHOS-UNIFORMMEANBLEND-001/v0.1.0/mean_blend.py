"""Sharp finite uniform-profile mixture risks at a prescribed overall mean."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from uniform_excess import solve as forward
def solve(profiles,mean,threshold):
    if not 1<=len(profiles)<=16:raise ValueError("invalid profile count")
    g=[[(F(a),F(b)) for a,b in s] for s in profiles]
    if any(not 1<=len(s)<=6 or any(a>=b for a,b in s) for s in g):raise ValueError("invalid supports")
    m,t=F(mean),F(threshold)
    M=[sum((a+b)/2 for a,b in s) for s in g]
    R=[forward(s,t) for s in g]
    s=[(F(x["probability_above"]),F(x["expected_excess"])) for x in R]
    vertices=[((i,F(1)),) for i,u in enumerate(M) if u==m]
    for i,j in combinations(range(len(g)),2):
        if min(M[i],M[j])<m<max(M[i],M[j]):
            q=(m-M[j])/(M[i]-M[j])
            vertices.append(((i,q),(j,1-q)))
    if not vertices:return dict(feasible=False)
    pts=[(sum(s[i][0]*w for i,w in v),sum(s[i][1]*w for i,w in v),v) for v in vertices]
    def witness(k):
        ok=[(p if k==0 else e if k==1 else e/p,v) for p,e,v in pts if k!=2 or p]
        if not ok:return None
        value,v=max(ok)
        return dict(value=str(value),mixture=[dict(profile=i,weight=str(w)) for i,w in v])
    return dict(feasible=True,vertex_count=len(vertices),probability=witness(0),expected_excess=witness(1),
        conditional_excess=witness(2),unconstrained_probability=str(max(p for p,e in s)),
        unconstrained_expected_excess=str(max(e for p,e in s)))
if __name__=="__main__":
    try:
        with open(sys.argv[1],encoding="utf-8") as f:d=json.loads(f.read(32769))
        if set(d)!={"profiles","mean","threshold"}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**d),indent=2,sort_keys=True))
    except (ValueError,TypeError,KeyError,IndexError,OSError,ZeroDivisionError) as e:raise SystemExit(str(e))
