"""Exact ambiguity under two raw rate measurements sharing a bounded offset."""
from fractions import Fraction as F
from itertools import combinations
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tail_noise import hull
from moment_blend import weights
from uniform_excess import solve as evaluate

def solve(profiles,mean,second_moment,target_threshold,measurement_thresholds,radius):
    if not 1<=len(profiles)<=7 or len(measurement_thresholds)!=2:raise ValueError("invalid dimensions")
    Q=[[(F(a),F(b)) for a,b in s] for s in profiles]
    if any(not 1<=len(s)<=6 or any(a>=b for a,b in s) for s in Q):raise ValueError("invalid supports")
    m,q,y,r=map(F,(mean,second_moment,target_threshold,radius));a,b=map(F,measurement_thresholds)
    if not 0<=r<=1 or a==b:raise ValueError("invalid error radius or thresholds")
    C=[]
    for s in Q:
        u=sum((l+h)/2 for l,h in s);C.append((F(1),u,u*u+sum((h-l)**2/12 for l,h in s)))
    W=[]
    for n in range(1,min(3,len(Q))+1):
        for ids in combinations(range(len(Q)),n):
            z=weights([C[i] for i in ids],(F(1),m,q))
            if z and all(w>0 for w in z):
                Z=[F(0)]*len(Q)
                for i,w in zip(ids,z):Z[i]=w
                W.append(tuple(Z))
    if not W:return dict(feasible=False)
    def lift(v):return [sum(x*y for x,y in zip(v,w)) for w in W]
    A=lift([F(evaluate(s,a)["probability_above"]) for s in Q])
    B=lift([F(evaluate(s,b)["probability_above"]) for s in Q])
    E=lift([F(evaluate(s,y)["expected_excess"]) for s in Q])
    D={}
    for i,(p,s,e) in enumerate(zip(A,B,E)):
        for j,(v,w,f) in enumerate(zip(A,B,E)):
            D[p-v-(s-w),p-v,e-f]=(i,j)
    def pair(z):return {D[z][0]:F(1)},{D[z][1]:F(1)}
    def combine(x,y,w):
        def interp(u,v):return {j:w*u.get(j,F(0))+(1-w)*v.get(j,F(0)) for j in u.keys()|v.keys()}
        return tuple(interp(u,v) for u,v in zip(x,y))
    S={}
    above=[];below=[]
    for z in D:
        if z[0]>0:above.append(z)
        elif z[0]<0:below.append(z)
        else:S[z[1:]]=pair(z)
    for x in above:
        for y in below:
            f=-y[0]/(x[0]-y[0]);p=f*x[1]+(1-f)*y[1];e=f*x[2]+(1-f)*y[2]
            if (p,e) not in S:S[p,e]=combine(pair(x),pair(y),f)
    H=hull(sorted(S))
    eligible=[(e,S[p,e]) for p,e in H if abs(p)<=2*r]
    for u,v in zip(H,H[1:]+H[:1]):
        for p in (-2*r,2*r):
            if min(u[0],v[0])<p<max(u[0],v[0]):
                f=(p-v[0])/(u[0]-v[0])
                eligible.append((f*u[1]+(1-f)*v[1],combine(S[u],S[v],f)))
    e,(U,V)=max(eligible,key=lambda row:row[0])
    def result(w):
        return dict(true_rates=[str(sum(x*Z[j] for j,x in w.items())) for Z in (A,B)],
                    expected_excess=str(sum(x*E[j] for j,x in w.items())),
                    weights=[str(sum(x*W[j][i] for j,x in w.items())) for i in range(len(Q))])
    upper,lower=result(U),result(V)
    rate=[F(x) for x in upper["true_rates"]];other=[F(x) for x in lower["true_rates"]]
    off=(other[0]-rate[0])/2
    upper["offset"]=str(off);lower["offset"]=str(-off)
    return dict(feasible=True,prior_width=str(max(E)-min(E)),worst_width=str(e),radius=str(r),
                common_raw_readings=[str((x+y)/2) for x,y in zip(rate,other)],lower=lower,upper=upper)

if __name__=="__main__":
    try:
        with open(sys.argv[1],"rb") as f:d=json.loads(f.read(32769))
        if set(d)!={"profiles","mean","second_moment","target_threshold","measurement_thresholds","radius"}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**d),sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError,ZeroDivisionError) as e:raise SystemExit(str(e))
