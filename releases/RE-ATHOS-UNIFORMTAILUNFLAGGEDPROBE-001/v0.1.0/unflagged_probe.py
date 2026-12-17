"""Sharp robustness to one unflagged reading fault under affine drift."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from affine_probe import rowreduce
from uniform_excess import solve as forward

def solve(profiles,mean,second_moment,target_threshold,schedules,offset_radius,drift_radius,mode):
    if len(profiles)!=5 or not 1<=len(schedules)<=8 or any(not 4<=len(s)<=5 for s in schedules) or mode not in ("visible","unflagged"):raise ValueError("invalid dimensions")
    g=[[(F(a),F(b)) for a,b in s] for s in profiles]
    if any(not 1<=len(s)<=6 or any(a>=b for a,b in s) for s in g):raise ValueError("invalid supports")
    m,q,t,R,S=map(F,(mean,second_moment,target_threshold,offset_radius,drift_radius)); Q=[tuple(map(F,s)) for s in schedules]
    if not 0<=R<=1 or not 0<=S<=1:raise ValueError("invalid radius")
    mus=[sum((a+b)/2 for a,b in G) for G in g]
    M=[u*u+sum((b-a)**2/12 for a,b in G) for u,G in zip(mus,g)]
    A=[[F(1)]*5,mus,M]
    for I in combinations(range(5),3):
        J=[j for j in range(5) if j not in I]
        H=rowreduce([[a[j] for j in I+tuple(J)]+[v] for a,v in zip(A,(F(1),m,q))],3)
        if H is not None:break
    else:raise ValueError("requires rank-three moment system")
    W=[None]*5
    for j,v in zip(I,H):W[j]=(v[-1],-v[3],-v[4])
    W[J[0]]=(F(0),F(1),F(0));W[J[1]]=(F(0),F(0),F(1))
    z=F(0)
    rows=[(a,b,z,z,c) for c,a,b in W]+[(z,z,a,b,c) for c,a,b in W]
    def dot(u,v):return sum(a*b for a,b in zip(u,v))
    def vector(v):return tuple(sum(a*b[j] for a,b in zip(v,W)) for j in range(3))
    E=vector([F(forward(G,t)["expected_excess"]) for G in g])
    P={x:vector([F(forward(G,x)["probability_above"]) for G in g]) for x in set().union(*map(set,Q))}
    def diff(X):return list(X[1:])+[-v for v in X[1:]]
    def affine(s,drop):
        O=[i for i in range(len(s)) if i not in drop]
        a,b=O[:2]
        A,B=[diff(P[s[i]]) for i in (a,b)]
        slope=[(y-x)/(b-a) for x,y in zip(A,B)];intercept=[x-a*y for x,y in zip(A,slope)]
        eq=[]
        for i in O[2:]:
            D=[x-y-i*w for x,y,w in zip(diff(P[s[i]]),intercept,slope)]
            if not any(D):continue
            if eq and D[0]*eq[0][1]==D[1]*eq[0][0]:continue
            eq.append(D)
        I=rows[:]
        for v,c in ((intercept,2*R),(slope,2*S)):
            I.extend([tuple(v)+(c,),tuple(-x for x in v)+(c,)])
        win=None
        for ids in combinations(range(len(I)),4-len(eq)):
            H=rowreduce([I[i][:4]+(-I[i][4],) for i in ids]+[tuple(v)+(z,) for v in eq],4)
            if H is None:continue
            X=[a[-1] for a in H]
            if any(dot(a[:4],X)+a[4]<0 for a in I):continue
            y=dot(diff(E),X)
            if win is None or y>win[0]:win=(y,X)
        if win is None:return None
        y,X=win
        def law(x,sign):
            os=sign*dot(intercept,X)/2;ds=sign*dot(slope,X)/2
            raw=[P[t][0]+dot(P[t][1:],x)+os+i*ds for i,t in enumerate(s)]
            return dict(weights=[str(w[0]+dot(w[1:],x)) for w in W],
                        expected_excess=str(E[0]+dot(E[1:],x)),offset=str(os),drift=str(ds),
                        unedited_raw_readings=list(map(str,raw)))
        U,V=law(X[:2],-1),law(X[2:],1)
        report=U["unedited_raw_readings"][:]
        if mode=="visible":
            report[drop[0]]=None
        else:
            # Assign the two potentially different coordinates to different laws.
            report[drop[1]]=V["unedited_raw_readings"][drop[1]]
        return dict(excluded_from_agreement=drop,worst_width=str(y),upper=U,lower=V,observed_readings=report)
    out=[]
    for s in Q:
        seq=[affine(s,i) for i in combinations(range(len(s)),1 if mode=="visible" else 2)]
        if any(x is None for x in seq):return dict(feasible=False)
        best=max(F(x["worst_width"]) for x in seq)
        out.append(dict(schedule=list(map(str,s)),worst_width=str(best),cases=seq))
    optimum=min(F(x["worst_width"]) for x in out)
    return dict(feasible=True,mode=mode,optimal_schedules=[x["schedule"] for x in out if F(x["worst_width"])==optimum],schedules=out)

if __name__=="__main__":
    try:
        with open(sys.argv[1],"rb") as f:d=json.loads(f.read(32769))
        if set(d)!={"profiles","mean","second_moment","target_threshold","schedules","offset_radius","drift_radius","mode"}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**d),sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError,ZeroDivisionError) as e:raise SystemExit(str(e))
