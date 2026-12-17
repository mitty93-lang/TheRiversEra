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

from tail_noise import solve

def noisy(u,v,p,e,r):
    B=[1-(3*u-v)/2,2*u-v,(v-u)/2,F(0),F(0)]
    D=[-1,3,-3,1,0];E=[-3,8,-6,0,1]
    z=F(0);I=[(a,b,z,z) for a,b in zip(D,E)]+[(z,z,a,b) for a,b in zip(D,E)]
    def dot(a,b):return sum(x*y for x,y in zip(a,b))
    M=[dot(D,p),dot(E,p),-dot(D,p),-dot(E,p)]
    J=[dot(D,e),dot(E,e),-dot(D,e),-dot(E,e)]
    I+=[M,[-x for x in M]];rhs=B+B+[2*r,2*r]
    top=F(0)
    for ix in combinations(range(12),4):
        w=hard([I[i] for i in ix],[-rhs[i] for i in ix])
        if w is not None and all(dot(a,w)+b>=0 for a,b in zip(I,rhs)):top=max(top,dot(J,w))
    return top

class Test(unittest.TestCase):
    def test_direct_pair_optimization(self):
        g=[[(i,i+1)] for i in range(5)]
        n=0
        for a in [(1,1,1,1,1),(1,0,2,0,2)]:
            u=sum(F(i*x,5) for i,x in enumerate(a));v=sum(F(i*i*x,5) for i,x in enumerate(a))
            for y in [F(2),F(3,2)]:
                _,e=rr(y)
                for r in (F(0),F(1,20),F(1,4)):
                    z=solve(g,u+F(1,2),u+v+F(1,3),y,[0,1,2,3,4,5],r)
                    self.assertTrue(z["feasible"])
                    for t in z["candidates"]:
                        p,_=rr(t["threshold"]); top=noisy(u,v,p,e,r)
                        self.assertEqual(F(t["worst_width"]),top)
                        for label in ("high","low"):
                            W=list(map(F,t[label]["weights"]));self.assertEqual(sum(W),1)
                            self.assertEqual(sum(i*x for i,x in enumerate(W)),u);self.assertEqual(sum(i*i*x for i,x in enumerate(W)),v)
                            self.assertLessEqual(abs(sum(x*q for x,q in zip(W,p))-F(t["common_report"])),r)
                            self.assertEqual(sum(x*q for x,q in zip(W,e)),F(t[label]["excess"]))
                        self.assertEqual(F(t["high"]["excess"])-F(t["low"]["excess"]),top)
                        n+=1
        print(f"{n} independent exact bounded-error design objectives and paired laws")
    def test_cli_and_saturation(self):
        a=json.loads(subprocess.check_output([sys.executable,"-I","-B","tail_noise.py","EXAMPLE.json"]))
        self.assertEqual(a["best_thresholds"],["4"])
        self.assertEqual(a["candidates"][4]["worst_width"],"1/20")
        g=[[(i,i+1)] for i in range(5)]
        for r in ("0","1/20","1/6","1","1/100"):
            z=solve(g,"5/2","25/3",2,[4],r)
            self.assertEqual(F(z["candidates"][0]["worst_width"]),min(F(1,6),F(r)))
if __name__=="__main__":unittest.main()
