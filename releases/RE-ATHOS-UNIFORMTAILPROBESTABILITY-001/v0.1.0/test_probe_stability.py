from fractions import Fraction as F
from itertools import combinations, product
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

from pathlib import Path

def hull(v):
    v=sorted(set(v))
    def cross(i,j,k): return (j[0]-i[0])*(k[1]-i[1])-(j[1]-i[1])*(k[0]-i[0])
    out=[]
    for L in (v,list(reversed(v))):
        a=[]
        for p in L:
            while len(a)>1 and cross(a[-2],a[-1],p)<=0:a.pop()
            a.append(p)
        out.extend(a[:-1])
    return out

from probe_stability import solve

def reference(u,v,Q,T,R,S,r,omit):
    C=[(1-(3*u-v)/2,-1,-3),(2*u-v,3,8),((v-u)/2,-3,-6),(F(0),1,0),(F(0),0,1)]
    V=[]
    for (a,b,c),(d,e,f) in combinations(C,2):
        z=b*f-c*e
        if z:
            x,y=(c*d-a*f)/z,(a*e-b*d)/z
            if all(g+h*x+i*y>=0 for g,h,i in C):V.append((x,y))
    H=hull((a-c,b-d) for (a,b),(c,d) in product(V,repeat=2))
    def coef(t,tail=False):
        t=F(t); P=[max(F(0),F(i+1)-max(F(i),t)) for i in range(5)]
        if tail:P=[p*((max(t,F(i))+i+1)/2-t) for i,p in enumerate(P)]
        return [sum(x*c[k] for x,c in zip(P,C)) for k in (1,2)]
    A=[];B=[]
    def add(row,b):A.append(row);B.append(b)
    for a,b in zip(H,H[1:]+H[:1]):
        x,y=b[0]-a[0],b[1]-a[1]
        add((y,-x,0,0),y*a[0]-x*a[1])
    for s in (-1,1):
        add((0,0,s,0),2*R);add((0,0,0,s),2*S)
    for i,t in enumerate(Q):
        if i in omit:continue
        a,b=coef(t)
        for s in (-1,1):add((s*a,s*b,s,s*i),2*r)
    ans=F(0);a,b=coef(T,True)
    for ids in combinations(range(len(A)),4):
        w=hard([A[i] for i in ids],[B[i] for i in ids])
        if w is not None and all(sum(x*y for x,y in zip(w,p))<=c for p,c in zip(A,B)):ans=max(ans,a*w[0]+b*w[1])
    return ans

class Tests(unittest.TestCase):
    def test_independent(self):
        with open("EXAMPLE.json") as h:q=json.load(h)
        n=0
        Z=solve(**q)
        for item in Z["candidates"]:
            Q=q["fixed_probes"]+[item["fifth_threshold"]]
            vals=[]
            for v in item["controls"]:
                w=reference(F(2),F(6),Q,2,F(1,20),F(1,20),F(1,100),v["omitted_from_agreement"])
                self.assertEqual(w,F(v["width"]));vals.append(w);n+=1
            self.assertEqual(max(vals),F(item["worst_width"]))
        print(f"{n} independent exact retained-reading joint-error controls")
    def test_cli(self):
        a=json.loads(subprocess.check_output([sys.executable,"-I","-B","probe_stability.py","EXAMPLE.json"]))
        self.assertEqual(a["optimal_fifth_thresholds"],["17/6"])
        self.assertEqual([r["worst_width"] for r in a["candidates"]],["3/25","7/50","3/50","34/225"])
        with open("EXAMPLE.json") as h:q=json.load(h)
        self.assertTrue(all(r["worst_width"]=="0" for r in solve(**(q|{"reading_radius":0}))["candidates"]))
        self.assertEqual(a,json.loads(json.dumps(solve(**(q|{"fifth_options":list(reversed(q["fifth_options"]))})))))
if __name__=="__main__":unittest.main()
