from fractions import Fraction as F
from itertools import combinations
import json,subprocess,sys,unittest
from tail_measure import solve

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

class T(unittest.TestCase):
    def test_independent(self):
        profiles=[[(i,i+1)] for i in range(5)]
        n=0
        for q in ([1,1,1,1,1],[0,2,2,1,0],[1,0,2,0,2],[2,1,0,1,1]):
            U=[F(x,5) for x in q]
            u=sum(i*x for i,x in enumerate(U));v=sum(i*i*x for i,x in enumerate(U))
            for target in (F(3,2),F(2),F(13,4)):
                R=solve(profiles,u+F(1,2),u+v+F(1,3),target,[0,1,2,3,4,5])
                self.assertTrue(R["feasible"])
                for row in R["candidates"]:
                    p,_=rr(row["measurement_threshold"]);_,e=rr(target)
                    w=F(row["worst_width"]);self.assertEqual(w,oracle(u,v,p,e))
                    for k in ("lower","upper"):
                        W=list(map(F,row[k]["weights"]))
                        self.assertEqual(sum(W),1);self.assertEqual(sum(i*x for i,x in enumerate(W)),u)
                        self.assertEqual(sum(i*i*x for i,x in enumerate(W)),v)
                        self.assertEqual(sum(a*b for a,b in zip(W,p)),F(row["witness_report"]))
                        self.assertEqual(sum(a*b for a,b in zip(W,e)),F(row[k]["expected_excess"]))
                    self.assertEqual(F(row["upper"]["expected_excess"])-F(row["lower"]["expected_excess"]),w)
                    n+=1
        print(f"{n} independent exact two-law design objectives and witnesses")
    def test_cli(self):
        r=json.loads(subprocess.check_output([sys.executable,"-I","-B","tail_measure.py","EXAMPLE.json"]))
        self.assertEqual(r["best_thresholds"],["4"])
        self.assertEqual(r["prior_width"],"1/6")
        self.assertEqual(r["candidates"][2]["worst_width"],"2/15")
        self.assertEqual(r["candidates"][4]["worst_width"],"0")
if __name__=="__main__":unittest.main()
