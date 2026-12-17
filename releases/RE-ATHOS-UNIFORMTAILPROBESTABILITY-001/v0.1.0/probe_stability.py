"""Exact fifth-probe stability with baseline noise and one unflagged outlier."""
from fractions import Fraction as F
from itertools import combinations,product
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from affine_probe import rowreduce
from uniform_excess import solve as forward

def eliminate(L):
    pos=[];neg=[];zero=[]
    for a,b in L:
        z=a[-1]
        if z>0:pos.append((a,b))
        elif z<0:neg.append((a,b))
        else:zero.append((a[:-1],b))
    for (a,b),(c,d) in product(pos,neg):
        zero.append((tuple(x/a[-1]-y/c[-1] for x,y in zip(a[:-1],c[:-1])),b/a[-1]-d/c[-1]))
    # Normalize and retain only the tightest parallel constraint.
    out={}
    for a,b in zero:
        f=next((abs(v) for v in a if v),F(1))
        k=tuple(v/f for v in a);b/=f
        out[k]=min(b,out.get(k,b))
    return list(out.items())

def hull(P):
    P=sorted(set(P))
    if len(P)<=1:return P
    H=[]
    def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    for q in [P,list(reversed(P))]:
        r=[]
        for a in q:
            while len(r)>=2 and cross(r[-2],r[-1],a)<=0:r.pop()
            r.append(a)
        H.extend(r[:-1])
    return H

def clip(P,a,b):
    if not P:return []
    def v(x):return sum(u*y for u,y in zip(a,x))-b
    Q=[]
    for A,B in zip(P,P[1:]+P[:1]):
        x,y=v(A),v(B)
        if x<=0:Q.append(A)
        if min(x,y)<0<max(x,y):
            w=y/(y-x);Q.append(tuple(w*i+(1-w)*j for i,j in zip(A,B)))
    return list(dict.fromkeys(Q))

def solve(profiles,mean,second_moment,target_threshold,fixed_probes,fifth_options,offset_radius,drift_radius,reading_radius):
    if len(profiles)!=5 or len(fixed_probes)!=4 or not 1<=len(fifth_options)<=8:raise ValueError("invalid dimensions")
    g=[[(F(a),F(b)) for a,b in s] for s in profiles]
    if any(not 1<=len(s)<=6 or any(a>=b for a,b in s) for s in g):raise ValueError("invalid supports")
    m,q,t,R,S,r=map(F,(mean,second_moment,target_threshold,offset_radius,drift_radius,reading_radius))
    if any(not 0<=x<=1 for x in (R,S,r)):raise ValueError("invalid radii")
    U=[sum((a+b)/2 for a,b in p) for p in g];M=[u*u+sum((b-a)**2/12 for a,b in p) for u,p in zip(U,g)]
    C=[[F(1)]*5,U,M]
    for I in combinations(range(5),3):
        J=tuple(i for i in range(5) if i not in I)
        B=rowreduce([[a[j] for j in I+J]+[v] for a,v in zip(C,(F(1),m,q))],3)
        if B is not None:break
    else:raise ValueError("moment columns must have rank three")
    W=[None]*5
    for j,b in zip(I,B):W[j]=(b[-1],-b[3],-b[4])
    W[J[0]]=(F(0),F(1),F(0));W[J[1]]=(F(0),F(0),F(1))
    V=[]
    for (a,b,c),(d,e,f) in combinations(W,2):
        z=b*f-c*e
        if not z:continue
        x,y=(c*d-a*f)/z,(a*e-b*d)/z
        if all(j+k*x+l*y>=0 for j,k,l in W):V.append((x,y))
    if not V:return dict(feasible=False)
    D=hull([(a-x,b-y) for (a,b),(x,y) in product(V,repeat=2)])
    def pcoeff(R):return tuple(sum(x*w[j] for x,w in zip(R,W)) for j in (1,2))
    E=pcoeff([F(forward(p,t)["expected_excess"]) for p in g])
    Q=list(map(F,fixed_probes));M=sorted(set(map(F,fifth_options)))
    C={t:pcoeff([F(forward(p,t)["probability_above"]) for p in g]) for t in set(Q+M)}
    cases=[]
    for yy in M:
        probes=Q+[yy];worst=None;case=[]
        for omit in combinations(range(5),2):
            z=F(0)
            A=[((z,z,z,F(1)),2*S),((z,z,z,F(-1)),2*S),((z,z,F(1),z),2*R),((z,z,F(-1),z),2*R)]
            for i,t0 in enumerate(probes):
                if i in omit:continue
                a,b=C[t0]
                for sign in (-1,1):A.append(((sign*a,sign*b,F(sign),F(sign*i)),2*r))
            J=eliminate(eliminate(A));P=D
            for a,b in J:P=clip(P,a,b)
            p=max(P,key=lambda x:sum(u*v for u,v in zip(x,E)))
            w=sum(u*v for u,v in zip(p,E))
            case.append(dict(omitted_from_agreement=omit,width=str(w),weight_coordinate_difference=list(map(str,p))))
            if worst is None or w>worst[0]:worst=(w,omit)
        cases.append(dict(fifth_threshold=str(yy),worst_width=str(worst[0]),worst_pair=worst[1],controls=case))
    best=min(F(x["worst_width"]) for x in cases)
    return dict(feasible=True,optimal_fifth_thresholds=[x["fifth_threshold"] for x in cases if F(x["worst_width"])==best],candidates=cases)

if __name__=="__main__":
    try:
        with open(sys.argv[1],"rb") as f:d=json.loads(f.read(32769))
        if set(d)!={"profiles","mean","second_moment","target_threshold","fixed_probes","fifth_options","offset_radius","drift_radius","reading_radius"}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**d),sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError,ZeroDivisionError) as e:raise SystemExit(str(e))
