from fractions import Fraction as F
from itertools import combinations,product
import json,subprocess,sys,unittest
from dropped_probe import solve

def clip(points,row,limit):
    if not points:return []
    out=[]
    def d(v):return sum(a*b for a,b in zip(row,v))-limit
    for a,b in zip(points,points[1:]+points[:1]):
        x,y=d(a),d(b)
        if x<=0:out.append(a)
        if (x<0<y) or (y<0<x):
            f=y/(y-x);out.append(tuple(f*u+(1-f)*v for u,v in zip(a,b)))
    return list(dict.fromkeys(out))

def hull(V):
    v=sorted(set(V))
    if len(v)<=1:return v
    def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    p=[]
    for order in [v,list(reversed(v))]:
        q=[]
        for x in order:
            while len(q)>1 and cross(q[-2],q[-1],x)<=0:q.pop()
            q.append(x)
        p.extend(q[:-1])
    return p

def direct(u,v,order,drop,t,R,S):
    C=[(1-(3*u-v)/2,-1,-3),(2*u-v,3,8),((v-u)/2,-3,-6),(F(0),1,0),(F(0),0,1)]
    V=[]
    for (a,b,c),(d,e,f) in combinations(C,2):
        D=b*f-c*e
        if D:
            x,y=(c*d-a*f)/D,(a*e-b*d)/D
            if all(g+h*x+i*y>=0 for g,h,i in C):V.append((x,y))
    P=hull([(a-c,b-d) for (a,b),(c,d) in product(V,repeat=2)])
    def vector(t,expected=False):
        t=F(t)
        p=[max(F(0),F(i+1)-max(F(i),t)) for i in range(5)]
        if expected:p=[x*((max(F(i),t)+i+1)/2-t) for i,x in enumerate(p)]
        return tuple(sum(w*x[j] for w,x in zip(p,C)) for j in (1,2))
    I=[i for i in range(len(order)) if i!=drop];a,b=I[:2]
    A,B=[vector(order[i]) for i in (a,b)]
    v01=tuple((y-x)/(b-a) for x,y in zip(A,B));v00=tuple(x-a*y for x,y in zip(A,v01))
    bounds=[(v00,2*R),(v01,2*S)]
    for i in I[2:]:bounds.append((tuple(x-y-i*z for x,y,z in zip(vector(order[i]),v00,v01)),F(0)))
    for A,B in bounds:
        P=clip(P,A,B)
        P=clip(P,[-v for v in A],B)
    t=vector(t,True)
    return max(sum(x*y for x,y in zip(t,p)) for p in P)

class T(unittest.TestCase):
    def test_independent(self):
        g=[[(i,i+1)] for i in range(5)]
        C=[["1/2","7/6","17/6"],["1/2","7/6","17/6","7/2"],["1/2",4,"3/2","3/2"]]
        n=0
        for w,T0,r in product(([1,1,1,1,1],[1,0,2,0,2]),(F(2),F(3,2)),(F(1,20),F(1,5))):
            U=[F(x,5) for x in w];u=sum(i*x for i,x in enumerate(U));v=sum(i*i*x for i,x in enumerate(U));s=F(1,20)
            Z=solve(g,u+F(1,2),u+v+F(1,3),T0,C,r,s)
            for row in Z["schedules"]:
                for q in row["cases"]:
                    d=q["dropped_index"];o=row["schedule"];top=F(q["worst_width"])
                    self.assertEqual(top,direct(u,v,o,d,T0,r,s))
                    received=[]
                    for k in ("upper","lower"):
                        V=q[k];W=list(map(F,V["weights"]));a,b=F(V["offset"]),F(V["drift"])
                        self.assertEqual(sum(W),1);self.assertEqual(sum(i*x for i,x in enumerate(W)),u)
                        self.assertEqual(sum(i*i*x for i,x in enumerate(W)),v)
                        self.assertLessEqual(abs(a),r);self.assertLessEqual(abs(b),s)
                        R=[]
                        for i,p in enumerate(map(F,o)):
                            if i!=d:R.append(sum(w*max(F(0),F(j+1)-max(F(j),p)) for j,w in enumerate(W))+a+i*b)
                        received.append(R)
                    self.assertEqual(*received)
                    self.assertEqual(F(q["upper"]["expected_excess"])-F(q["lower"]["expected_excess"]),top)
                    n+=1
        print(f"{n} independent exact no-loss/erasure objectives and paired-law checks")
    def test_cli(self):
        z=json.loads(subprocess.check_output([sys.executable,"-I","-B","dropped_probe.py","EXAMPLE.json"]))
        self.assertEqual([x["worst_width"] for x in z["schedules"]],["13/90","0","2/15"])
        self.assertEqual(z["schedules"][0]["cases"][0]["worst_width"],"0")
        self.assertTrue(all(x["worst_width"]=="0" for x in z["schedules"][1]["cases"]))
if __name__=="__main__":unittest.main()
