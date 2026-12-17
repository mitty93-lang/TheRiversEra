from fractions import Fraction as F
from itertools import combinations
import json,subprocess,sys,unittest

def hard(A,b):
    B=[[F(x) for x in r]+[F(t)] for r,t in zip(A,b)]
    k=len(B)
    for j in range(k):
        p=next((i for i in range(j,k) if B[i][j]),None)
        if p is None:return None
        B[j],B[p]=B[p],B[j]
        x=B[j][j];B[j]=[v/x for v in B[j]]
        for i in range(k):
            if i!=j:
                x=B[i][j];B[i]=[a-x*b for a,b in zip(B[i],B[j])]
    return [r[-1] for r in B]

def oracle(u,v,p,e):
    # Parameterize each feasible five-profile law by its last two weights.
    B=[1-(3*u-v)/2,2*u-v,(v-u)/2,F(0),F(0)]
    D=[-1,3,-3,1,0]; E=[-3,8,-6,0,1]
    z=F(0);I=[(a,b,z,z) for a,b in zip(D,E)]+[(z,z,a,b) for a,b in zip(D,E)]
    lim=B+B
    def dot(a,b):return sum(x*y for x,y in zip(a,b))
    P=[dot(D,p),dot(E,p),-dot(D,p),-dot(E,p)]
    O=[dot(D,e),dot(E,e),-dot(D,e),-dot(E,e)]
    M=None
    for ii in combinations(range(10),3 if any(P) else 4):
        A=[I[i] for i in ii];b=[-lim[i] for i in ii]
        if any(P):A.append(P);b.append(z)
        x=hard(A,b)
        if x is not None and all(dot(a,x)+c>=0 for a,c in zip(I,lim)):
            val=dot(O,x)
            if M is None or val>M:M=val
    return M

def rr(t):
    t=F(t)
    p=[max(F(0),F(i+1)-max(F(i),t)) for i in range(5)]
    return p,[h*((max(t,F(i))+i+1)/2-t) if h else F(0) for i,h in enumerate(p)]

from tail_common_bias import solve

def oracle_pair(u,v,p,q,e,r,common=True):
    B=[1-(3*u-v)/2,2*u-v,(v-u)/2,F(0),F(0)]
    D=[-1,3,-3,1,0];E=[-3,8,-6,0,1];z=F(0)
    I=[(a,b,z,z) for a,b in zip(D,E)]+[(z,z,a,b) for a,b in zip(D,E)]
    def dot(a,b):return sum(x*y for x,y in zip(a,b))
    def row(w):return [dot(D,w),dot(E,w),-dot(D,w),-dot(E,w)]
    P,Q,J=map(row,(p,q,e));rhs=B+B
    for Z in ([P] if common else [P,Q]):
        I.extend([Z,[-x for x in Z]]);rhs += [2*r,2*r]
    eq=[a-b for a,b in zip(P,Q)] if common else [0]*4
    top=F(0)
    for ix in combinations(range(len(I)),3 if any(eq) else 4):
        A=[I[i] for i in ix];b=[-rhs[i] for i in ix]
        if any(eq):A.append(eq);b.append(z)
        a=hard(A,b)
        if a is not None and all(dot(s,a)+w>=0 for s,w in zip(I,rhs)):top=max(top,dot(J,a))
    return top

class T(unittest.TestCase):
    def test_independent(self):
        data=[[(i,i+1)] for i in range(5)]
        n=0
        for w in ((1,1,1,1,1),(1,0,2,0,2)):
            u=sum(F(i*x,5) for i,x in enumerate(w));v=sum(F(i*i*x,5) for i,x in enumerate(w))
            for t in (F(2),F(3,2)):
                _,e=rr(t)
                for a,b in ((0,1),(1,3),(1,4),(2,3),(2,4),(0,5)):
                    p,_=rr(a);q,_=rr(b)
                    for r in (F(0),F(1,20),F(1,3)):
                        z=solve(data,u+F(1,2),u+v+F(1,3),t,[a,b],r)
                        width=F(z["worst_width"])
                        self.assertEqual(width,oracle_pair(u,v,p,q,e,r))
                        obs=list(map(F,z["common_raw_readings"]))
                        for k in ("upper","lower"):
                            j=z[k];W=list(map(F,j["weights"]));off=F(j["offset"])
                            self.assertEqual(sum(W),1);self.assertEqual(sum(i*x for i,x in enumerate(W)),u)
                            self.assertEqual(sum(i*i*x for i,x in enumerate(W)),v)
                            self.assertLessEqual(abs(off),r)
                            self.assertEqual([sum(x*y for x,y in zip(W,U))+off for U in (p,q)],obs)
                            self.assertEqual(sum(x*y for x,y in zip(W,e)),F(j["expected_excess"]))
                        self.assertEqual(F(z["upper"]["expected_excess"])-F(z["lower"]["expected_excess"]),width)
                        n+=1
        print(f"{n} independent exact common-bias width and witness checks")
    def test_cli_and_error_structure(self):
        out=json.loads(subprocess.check_output([sys.executable,"-I","-B","tail_common_bias.py","EXAMPLE.json"]))
        self.assertEqual(out["worst_width"],"0")
        p,_=rr(1);q,_=rr(3);_,e=rr(2)
        alt=oracle_pair(F(2),F(6),p,q,e,F(1,20),False)
        self.assertEqual(alt,F(1,20))
if __name__=="__main__":unittest.main()
