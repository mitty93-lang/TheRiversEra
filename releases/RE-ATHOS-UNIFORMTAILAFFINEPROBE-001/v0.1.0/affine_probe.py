"""Exact order effects in three raw frequency readings under bounded affine drift."""
from fractions import Fraction as F
from itertools import combinations,permutations
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from uniform_excess import solve as forward

def rowreduce(A,pivots):
    B=[list(map(F,a)) for a in A]
    for j in range(pivots):
        k=next((i for i in range(j,len(B)) if B[i][j]),None)
        if k is None:return None
        B[j],B[k]=B[k],B[j];x=B[j][j];B[j]=[v/x for v in B[j]]
        for i in range(len(B)):
            if i!=j:
                x=B[i][j]
                B[i]=[u-x*v for u,v in zip(B[i],B[j])]
    return B

def solve(profiles,mean,second_moment,target_threshold,measurement_thresholds,offset_radius,drift_radius):
    if len(profiles)!=5 or len(measurement_thresholds)!=3:raise ValueError("requires five profiles and three distinct thresholds")
    g=[[(F(a),F(b)) for a,b in s] for s in profiles]
    if any(not 1<=len(s)<=6 or any(a>=b for a,b in s) for s in g):raise ValueError("invalid support")
    m,q,t,R,S=map(F,(mean,second_moment,target_threshold,offset_radius,drift_radius))
    thresholds=tuple(map(F,measurement_thresholds))
    if len(set(thresholds))!=3 or not 0<=R<=1 or not 0<=S<=1:raise ValueError("invalid threshold or error radius")
    mu=[sum((a+b)/2 for a,b in g0) for g0 in g]
    M=[u*u+sum((b-a)**2/12 for a,b in s) for u,s in zip(mu,g)]
    C=[[F(1)]*5,mu,M]
    for I in combinations(range(5),3):
        J=[j for j in range(5) if j not in I]
        H=rowreduce([[a[j] for j in I+tuple(J)]+[v] for a,v in zip(C,(F(1),m,q))],3)
        if H is not None:break
    else:raise ValueError("moment columns must have rank three in this version")
    W=[None]*5
    for j,v in zip(I,H):W[j]=(v[-1],-v[3],-v[4])
    W[J[0]]=(F(0),F(1),F(0));W[J[1]]=(F(0),F(0),F(1))
    z=F(0)
    rows=[(a,b,z,z,c) for c,a,b in W]+[(z,z,a,b,c) for c,a,b in W]
    def dot(u,v):return sum(x*y for x,y in zip(u,v))
    def vector(values):
        return tuple(sum(x*y[j] for x,y in zip(values,W)) for j in range(3))
    P={x:vector([F(forward(s,x)["probability_above"]) for s in g]) for x in thresholds}
    E=vector([F(forward(s,t)["expected_excess"]) for s in g])
    def diff(f):return list(f[1:])+[-x for x in f[1:]]
    target=diff(E);output=[]
    for place in sorted(permutations(thresholds)):
        A,B,C=[P[i] for i in place]
        contrast=[a-2*b+c for a,b,c in zip(diff(A),diff(B),diff(C))]
        slope=[b-a for a,b in zip(diff(A),diff(B))]
        inequalities=rows[:]
        for x,L in ((diff(A),2*R),(slope,2*S)):
            inequalities.extend([tuple(x)+(L,),tuple(-a for a in x)+(L,)])
        winner=None
        for ids in combinations(range(len(inequalities)),3 if any(contrast) else 4):
            V=[list(inequalities[i][:4])+[-inequalities[i][4]] for i in ids]
            if any(contrast):V.append(contrast+[z])
            H=rowreduce(V,4)
            if H is None:continue
            x=[h[-1] for h in H]
            if any(dot(a[:4],x)+a[4]<0 for a in inequalities):continue
            y=dot(target,x)
            if winner is None or y>winner[0]:winner=(y,x)
        if winner is None:return dict(feasible=False)
        y,x=winner
        def law(v):
            return dict(weights=[str(w[0]+dot(w[1:],v)) for w in W],
                        rates=[str(P[i][0]+dot(P[i][1:],v)) for i in place],
                        expected_excess=str(E[0]+dot(E[1:],v)))
        U,V=law(x[:2]),law(x[2:])
        du=[F(a)-F(b) for a,b in zip(U["rates"],V["rates"])]
        for a,sign in ((U,-1),(V,1)):
            a["offset"]=str(sign*du[0]/2);a["drift"]=str(sign*(du[1]-du[0])/2)
        output.append(dict(order=list(map(str,place)),worst_width=str(y),upper=U,lower=V))
    best=min(F(r["worst_width"]) for r in output)
    return dict(feasible=True,optimal_orders=[r["order"] for r in output if F(r["worst_width"])==best],orders=output)

if __name__=="__main__":
    try:
        with open(sys.argv[1],"rb") as f:d=json.loads(f.read(32769))
        if set(d)!={"profiles","mean","second_moment","target_threshold","measurement_thresholds","offset_radius","drift_radius"}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**d),sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError,ZeroDivisionError) as e:raise SystemExit(str(e))
