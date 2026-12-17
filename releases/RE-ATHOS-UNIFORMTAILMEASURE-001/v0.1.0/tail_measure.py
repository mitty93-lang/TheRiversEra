"""Design one exact exceedance-frequency measurement for excess identification."""
from fractions import Fraction as F
from itertools import combinations
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from moment_blend import weights
from uniform_excess import solve as evaluate

def solve(profiles,mean,second_moment,target_threshold,measurement_thresholds):
    if not 1<=len(profiles)<=8 or not 1<=len(measurement_thresholds)<=10:raise ValueError("invalid dimensions")
    g=[[(F(a),F(b)) for a,b in s] for s in profiles]
    if any(not 1<=len(s)<=6 or any(a>=b for a,b in s) for s in g):raise ValueError("invalid supports")
    m,q,y=map(F,(mean,second_moment,target_threshold)); ts=sorted(set(map(F,measurement_thresholds)))
    C=[]
    for s in g:
        u=sum((a+b)/2 for a,b in s);C.append((F(1),u,u*u+sum((b-a)**2/12 for a,b in s)))
    W=[]
    for n in range(1,min(3,len(g))+1):
        for ids in combinations(range(len(g)),n):
            w=weights([C[i] for i in ids],(F(1),m,q))
            if not w or not all(x>0 for x in w):continue
            r=[F(0)]*len(g)
            for i,x in zip(ids,w):r[i]=x
            W.append(tuple(r))
    if not W:return dict(feasible=False)
    def linear(s):
        return [sum(a*b for a,b in zip(w,s)) for w in W]
    E=linear([F(evaluate(s,y)["expected_excess"]) for s in g])
    def pairwise(P):
        knots=sorted(set(P)); best=None
        for p in knots:
            e=[(v,w) for x,v,w in zip(P,E,W) if x==p]
            for i,j in combinations(range(len(P)),2):
                x,z=P[i],P[j]
                if min(x,z)<p<max(x,z):
                    a=(p-z)/(x-z)
                    e.append((a*E[i]+(1-a)*E[j],tuple(a*u+(1-a)*v for u,v in zip(W[i],W[j]))))
            lo,hi=min(e),max(e)
            width=hi[0]-lo[0]
            if best is None or width>best[0]:best=(width,p,lo,hi)
        return best
    def mix(z):
        y,w=z
        return dict(expected_excess=str(y),weights=[str(x) for x in w])
    rows=[]
    for t in ts:
        P=linear([F(evaluate(s,t)["probability_above"]) for s in g])
        width,p,lo,hi=pairwise(P)
        rows.append(dict(measurement_threshold=str(t),worst_width=str(width),witness_report=str(p),lower=mix(lo),upper=mix(hi)))
    rank=min(F(r["worst_width"]) for r in rows)
    return dict(feasible=True,prior_width=str(max(E)-min(E)),best_thresholds=[r["measurement_threshold"] for r in rows if F(r["worst_width"])==rank],candidates=rows)

if __name__=="__main__":
    try:
        with open(sys.argv[1],"rb") as f:d=json.loads(f.read(32769))
        if set(d)!={"profiles","mean","second_moment","target_threshold","measurement_thresholds"}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**d),sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError,ZeroDivisionError) as e:raise SystemExit(str(e))
