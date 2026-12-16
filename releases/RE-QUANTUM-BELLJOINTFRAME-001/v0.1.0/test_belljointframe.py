from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json,subprocess,sys,unittest
from belljointframe import solve
HERE=Path(__file__).parent
EX=json.loads((HERE/"EXAMPLE.json").read_text())
P={"I":((1,0),(0,1)),"X":((0,1),(1,0)),"Z":((1,0),(0,-1)),"Y":((0,-1j),(1j,0))}
S=[(1,0),(0,1),(1,1),(1,-1),(1,1j),(1,-1j)]

def vec(seq,s):
    x=s
    for a in seq:x=[sum(v*w for v,w in zip(r,x)) for r in P[a]]
    z=sum(complex(v).conjugate()*w for v,w in zip(s,x))
    return F(int(z.real)**2+int(z.imag)**2,sum(int(abs(v))**2 for v in s)**2)

def vals(c):
    return sum(vec(c,s) for s in S)/6
VALUES={z:vals(z) for n in (3,4) for z in product(P,repeat=n)}

def independent(s):
    A=s["left"];B=s["right"]; ls=list(A);rs=list(B)
    pairs=list(product(ls,rs))
    E={ab:[(p,q,F(u)*F(v)) for (p,u),(q,v) in product(A[ab[0]].items(),B[ab[1]].items())] for ab in pairs}
    jt={ab:{k:sum(w*VALUES[p,q,k] for p,q,w in E[ab]) for k in P} for ab in pairs}
    sp={ab:{(a,b):sum(w*VALUES[p,q,a,b] for p,q,w in E[ab]) for a,b in product(P,repeat=2)} for ab in pairs}
    j=max(sum(jt[ab][k] for ab,k in zip(pairs,f)) for f in product(P,repeat=len(pairs)))
    q=max(sum(sp[a,b][x[i],y[j]] for i,a in enumerate(ls) for j,b in enumerate(rs))
          for x in product(P,repeat=len(ls)) for y in product(P,repeat=len(rs)))
    return j,q

class Qualification(unittest.TestCase):
    def test_joint_strictly_beats_all_separate(self):
        r=solve(EX)
        self.assertEqual([r[k]["identity_probability"] for k in ("joint","separate_optimum")],["131/465","259/930"])
        self.assertEqual(independent(EX),tuple(F(r[k]["mean_fidelity"]) for k in ("joint","separate_optimum")))
    def test_independent_exact_policy_games(self):
        for i in range(24):
            s={}
            for j,key in enumerate(("left","right")):
                vals=[1+(i*k+k*k+j*(k+5)+i//3)%7 for k in range(8)]
                scale=sum(vals)
                s[key]={f:{p:str(F(vals[4*m+n],scale)) for n,p in enumerate(P)} for m,f in enumerate("ab")}
            r=solve(s);self.assertEqual(independent(s),tuple(F(r[k]["mean_fidelity"]) for k in ("joint","separate_optimum")))
            self.assertGreaterEqual(F(r["separate_optimum"]["identity_probability"]),F(r["individual_greedy"]["identity_probability"]))
    def test_identical_access_with_single_flags(self):
        s={"left":{"a":{"X":1}},"right":{"b":{"Z":1}}};r=solve(s)
        self.assertEqual([r[k]["identity_probability"] for k in ("joint","separate_optimum")],["1","1"])
    def test_invalid_scope(self):
        with self.assertRaises(ValueError):solve(dict(EX,left={"a":{},"b":{},"c":{}}))
    def test_isolated_cli(self):
        p=subprocess.run([sys.executable,"-B","-I",str(HERE/"belljointframe.py"),str(HERE/"EXAMPLE.json")],capture_output=True,check=True)
        self.assertEqual(p.stdout,(HERE/"EXAMPLE-RESULT.json").read_bytes())
