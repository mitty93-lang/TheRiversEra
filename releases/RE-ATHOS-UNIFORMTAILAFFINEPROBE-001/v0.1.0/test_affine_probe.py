from fractions import Fraction as F
from itertools import combinations,product
import json,sys,subprocess,unittest
from affine_probe import solve

def oracle(u,v,order,t,R,S):
    C=[(1-(3*u-v)/2,-1,-3),(2*u-v,3,8),((v-u)/2,-3,-6),(F(0),1,0),(F(0),0,1)]
    V=[]
    for (a,b,c),(d,e,f) in combinations(C,2):
        D=b*f-c*e
        if D:
            x,y=(c*d-a*f)/D,(a*e-b*d)/D
            if all(g+h*x+i*y>=0 for g,h,i in C):V.append((x,y))
    def coeff(z,excess=False):
        z=F(z)
        p=[max(F(0),F(i+1)-max(F(i),z)) for i in range(5)]
        if excess:p=[w*((max(z,F(i))+i+1)/2-z) for i,w in enumerate(p)]
        return tuple(sum(w*x[j] for w,x in zip(p,C)) for j in (1,2))
    A,B,G=map(coeff,order)
    X=tuple(a-2*b+c for a,b,c in zip(A,B,G))
    assert X!=(0,0)
    Y=(X[1],-X[0]);j=0 if Y[0] else 1
    points=set((a-d,b-e) for (a,b),(d,e) in product(V,repeat=2))
    def dot(a,b):return sum(x*y for x,y in zip(a,b))
    D={x:dot(X,x) for x in points}
    vals=[x[j]/Y[j] for x,w in D.items() if not w]
    for a,b in combinations(D,2):
        u,v=D[a],D[b]
        if min(u,v)<0<max(u,v):
            vals.append((a[j]*v-b[j]*u)/(v-u)/Y[j])
    cap=max(vals)
    for a,r in ((A,R),(tuple(b-a for a,b in zip(A,B)),S)):
        f=abs(dot(Y,a))
        if f:cap=min(cap,2*r/f)
    return cap*abs(dot(Y,coeff(t,True)))

class T(unittest.TestCase):
    def test_independent(self):
        g=[[(i,i+1)] for i in range(5)]
        n=0
        for a in ([1,1,1,1,1],[1,0,2,0,2],[0,2,1,2,0]):
            U=[F(i,5) for i in a];u=sum(i*x for i,x in enumerate(U));v=sum(i*i*x for i,x in enumerate(U))
            for t,R,S in product((F(2),F(3,2)),(F(1,20),F(1,5)),(F(1,20),)):
                z=solve(g,u+F(1,2),u+v+F(1,3),t,["1/2","3/2",4],R,S)
                for a in z["orders"]:
                    order=list(map(F,a["order"]));x=F(a["worst_width"])
                    self.assertEqual(x,oracle(u,v,order,t,R,S))
                    laws=[]
                    for k in ("upper","lower"):
                        item=a[k];W=list(map(F,item["weights"]));o,d=F(item["offset"]),F(item["drift"])
                        self.assertEqual(sum(W),1)
                        self.assertEqual(sum(i*w for i,w in enumerate(W)),u)
                        self.assertEqual(sum(i*i*w for i,w in enumerate(W)),v)
                        self.assertLessEqual(abs(o),R);self.assertLessEqual(abs(d),S)
                        P=[sum(w*max(F(0),F(i+1)-max(F(i),t0)) for i,w in enumerate(W)) for t0 in order]
                        self.assertEqual(P,list(map(F,item["rates"])))
                        laws.append([p+o+i*d for i,p in enumerate(P)])
                    self.assertEqual(*laws)
                    self.assertEqual(F(a["upper"]["expected_excess"])-F(a["lower"]["expected_excess"]),x)
                    n+=1
        print(f"{n} independent exact ordered-drift ambiguity and law checks")
    def test_cli(self):
        z=json.loads(subprocess.check_output([sys.executable,"-I","-B","affine_probe.py","EXAMPLE.json"]))
        self.assertEqual(z["optimal_orders"],[["1/2","4","3/2"],["3/2","4","1/2"]])
        self.assertEqual(z["orders"][0]["worst_width"],"1/12")
if __name__=="__main__":unittest.main()
