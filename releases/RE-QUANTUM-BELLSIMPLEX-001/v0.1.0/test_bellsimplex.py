from fractions import Fraction as F
from itertools import combinations,product
from pathlib import Path
import json,subprocess,sys,unittest
from bellsimplex import solve
HERE=Path(__file__).parent
EX=json.loads((HERE/"EXAMPLE.json").read_text())
P={"I":((1,0),(0,1)),"X":((0,1),(1,0)),"Y":((0,-1j),(1j,0)),"Z":((1,0),(0,-1))}
S=[(1,1),(1,0),(1,1j)]
def fidelity(a,b,s):
    mul=lambda M,v:[sum(x*y for x,y in zip(row,v)) for row in M]
    z=sum(complex(x).conjugate()*y for x,y in zip(s,mul(P[a],mul(P[b],s))))
    return F(int(z.real)**2+int(z.imag)**2,sum(int(abs(x))**2 for x in s)**2)
L={(a,b,i):fidelity(a,b,s) for a,b,(i,s) in product(P,P,enumerate(S))}
def axes(d,p):
    return tuple(sum(F(w)*L[p[f],b,i] for f,dist in d.items() for b,w in dist.items()) for i in range(3))

def eliminate(rows):
    m=[list(map(F,r)) for r in rows]
    for j in range(3):
        i=next((i for i in range(j,3) if m[i][j]),None)
        if i is None:return
        m[i],m[j]=m[j],m[i]
        m[j]=[x/m[j][j] for x in m[j]]
        for i in range(3):
            if i!=j:
                t=m[i][j];m[i]=[a-t*b for a,b in zip(m[i],m[j])]
    return tuple(r[-1] for r in m)

def dual(d):
    # Minimize z with z >= every policy's payoff under an axis distribution
    # (u,v,1-u-v). Take exact vertices from intersecting active planes.
    keys=sorted(d)
    payoffs=set(axes(d,dict(zip(keys,p))) for p in product(P,repeat=len(keys)))
    # A row (a,b,c,d) is interpreted as a*u+b*v+c*z >= d.
    rows=[(1,0,0,0),(0,1,0,0),(-1,-1,0,-1)]
    rows.extend((z-x,z-y,1,z) for x,y,z in sorted(payoffs))
    vertices=[]
    for planes in combinations(rows,3):
        v=eliminate(planes)
        if v is not None and all(a*v[0]+b*v[1]+c*v[2]>=d for a,b,c,d in rows):vertices.append(v)
    return min(vertices,key=lambda v:v[2])

def independently_certify(d,r,test):
    u,v,bound=dual(d)
    w=[(F(z["weight"]),axes(d,z["policy"])) for z in r["witness"]]
    actual=min(sum(q*a[i] for q,a in w) for i in range(3))
    test.assertEqual(sum(q for q,_ in w),1)
    test.assertEqual(bound,actual)
    test.assertEqual(F(r["best_unrestricted_worst"]),actual)
    test.assertTrue(0<=u and 0<=v and u+v<=1)
    test.assertLessEqual(len(w),3)

class Qualification(unittest.TestCase):
    def test_strict_three_policy_gap(self):
        r=solve(EX);independently_certify(EX,r,self)
        self.assertGreater(F(r["best_unrestricted_worst"]),F(r["best_two_policy_worst"]))
        self.assertEqual(len(r["witness"]),3)
    def test_independent_statevector_dual_cases(self):
        for q in range(24):
            raw=[1+(q*i+2*i*i+q*i*i)%11 for i in range(8)]
            total=sum(raw)
            s={f:{k:str(F(raw[4*j+i],total)) for i,k in enumerate(P)} for j,f in enumerate("ab")}
            independently_certify(s,solve(s),self)
    def test_degenerate_identity(self):
        x={"only":{"I":1}};r=solve(x)
        self.assertEqual(r["best_unrestricted_worst"],"1");independently_certify(x,r,self)
    def test_invalid_flag_count(self):
        with self.assertRaises(ValueError):solve({"a":{"I":1},"b":{},"c":{}})
    def test_actual_isolated_cli(self):
        p=subprocess.run([sys.executable,"-B","-I",str(HERE/"bellsimplex.py"),str(HERE/"EXAMPLE.json")],capture_output=True,check=True)
        self.assertEqual(p.stdout,(HERE/"EXAMPLE-RESULT.json").read_bytes())
