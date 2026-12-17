"""Design one tail-frequency measurement with a deterministic error bound."""
from fractions import Fraction as F
from itertools import combinations
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from moment_blend import weights
from uniform_excess import solve as evaluate

def hull(points):
    def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    if len(points)<2:return points
    ends=[]
    for order in (points,list(reversed(points))):
        side=[]
        for p in order:
            while len(side)>=2 and cross(side[-2],side[-1],p)<=0:side.pop()
            side.append(p)
        ends.extend(side[:-1])
    return ends

def solve(profiles,mean,second_moment,target_threshold,measurement_thresholds,radius):
    if not 1<=len(profiles)<=8 or not 1<=len(measurement_thresholds)<=10:raise ValueError("invalid dimensions")
    Q=[[(F(a),F(b)) for a,b in s] for s in profiles]
    if any(not 1<=len(s)<=6 or any(a>=b for a,b in s) for s in Q):raise ValueError("invalid supports")
    m,q,y,r=map(F,(mean,second_moment,target_threshold,radius))
    if not 0<=r<=1:raise ValueError("radius outside [0,1]")
    T=sorted(set(map(F,measurement_thresholds)));A=[]
    for s in Q:
        a=sum((l+h)/2 for l,h in s);A.append((F(1),a,a*a+sum((h-l)**2/12 for l,h in s)))
    W=[]
    for n in range(1,min(3,len(Q))+1):
        for S in combinations(range(len(Q)),n):
            z=weights([A[i] for i in S],(F(1),m,q))
            if z and all(v>0 for v in z):
                w=[F(0)]*len(Q)
                for i,v in zip(S,z):w[i]=v
                W.append(tuple(w))
    if not W:return dict(feasible=False)
    def lifts(s):return [sum(a*b for a,b in zip(s,w)) for w in W]
    E=lifts([F(evaluate(s,y)["expected_excess"]) for s in Q])
    rows=[]
    for t in T:
        P=lifts([F(evaluate(s,t)["probability_above"]) for s in Q])
        D={(p-v,e-f):(i,j) for i,(p,e) in enumerate(zip(P,E)) for j,(v,f) in enumerate(zip(P,E))}
        H=hull(sorted(D))
        bucket=[(p,e,w,w,F(1)) for w in H for p,e in [w] if abs(p)<=2*r]
        for a,b in zip(H,H[1:]+H[:1]):
            for x in (-2*r,2*r):
                if min(a[0],b[0])<x<max(a[0],b[0]):
                    k=(x-b[0])/(a[0]-b[0])
                    bucket.append((x,k*a[1]+(1-k)*b[1],a,b,k))
        _,width,a,b,k=max(bucket,key=lambda z:z[1])
        def make(j):
            u,v=D[a][j],D[b][j]
            return dict(probability=str(k*P[u]+(1-k)*P[v]),excess=str(k*E[u]+(1-k)*E[v]),
                        weights=[str(k*x+(1-k)*y) for x,y in zip(W[u],W[v])])
        high,low=make(0),make(1)
        midpoint=(F(high["probability"])+F(low["probability"]))/2
        rows.append(dict(threshold=str(t),worst_width=str(width),common_report=str(midpoint),high=high,low=low))
    best=min(F(d["worst_width"]) for d in rows)
    return dict(feasible=True,prior_width=str(max(E)-min(E)),radius=str(r),best_thresholds=[d["threshold"] for d in rows if F(d["worst_width"])==best],candidates=rows)

if __name__=="__main__":
    try:
        with open(sys.argv[1],"rb") as f:d=json.loads(f.read(32769))
        if set(d)!={"profiles","mean","second_moment","target_threshold","measurement_thresholds","radius"}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**d),sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError,ZeroDivisionError) as e:raise SystemExit(str(e))
