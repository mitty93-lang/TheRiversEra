from fractions import Fraction as F
from itertools import combinations_with_replacement,product
from pathlib import Path
import json,subprocess,sys,unittest
from bellmix import solve
HERE=Path(__file__).parent
EX=json.loads((HERE/"EXAMPLE.json").read_text())
P={"I":((1,0),(0,1)),"X":((0,1),(1,0)),"Y":((0,-1j),(1j,0)),"Z":((1,0),(0,-1))}
S=[(1,0),(0,1),(1,1),(1,-1),(1,1j),(1,-1j)]

def f(a,b,s):
    mul=lambda M,v:[sum(x*y for x,y in zip(row,v)) for row in M]
    z=sum(complex(x).conjugate()*y for x,y in zip(s,mul(P[a],mul(P[b],s))))
    return F(int(z.real)**2+int(z.imag)**2,sum(int(abs(x))**2 for x in s)**2)
table={(a,b,k):f(a,b,s) for a,b,(k,s) in product(P,P,enumerate(S))}
def scores(d,policy):
    return [sum(F(v)*table[policy[c],p,k] for c,row in d.items() for p,v in row.items()) for k in range(6)]
def can_exceed(a,b,q):
    lo,hi=F(0),F(1)
    for x,y in zip(a,b):
        d=y-x
        if not d and x<=q:return False
        if d>0:lo=max(lo,(q-x)/d)
        elif d<0:hi=min(hi,(q-x)/d)
    return lo<hi or (lo==hi and all(x+lo*(y-x)>q for x,y in zip(a,b)))

def independent(d,r,test):
    keys=sorted(d);policies=list(product(P,repeat=len(keys)))
    s=[scores(d,dict(zip(keys,p))) for p in policies]
    test.assertEqual(F(r["best_deterministic_worst"]),max(map(min,s)))
    z=r["optimized_two_policy"]; q=F(z["worst"]);t=F(z["weight_b"])
    a=scores(d,z["policy_a"]);b=scores(d,z["policy_b"])
    mixed=[x+t*(y-x) for x,y in zip(a,b)]
    test.assertEqual(min(mixed),q)
    test.assertEqual(sum(mixed)/6,F(z["mean"]))
    for i,j in combinations_with_replacement(range(len(s)),2):
        test.assertFalse(can_exceed(s[i],s[j],q))

class Qualification(unittest.TestCase):
    def test_mixing_improves_global_deterministic_worst(self):
        r=solve(EX);independent(EX,r,self)
        self.assertGreater(F(r["optimized_two_policy"]["worst"]),F(r["best_deterministic_worst"]))
    def test_independent_exact_statevector_inequalities(self):
        n=0
        for q,r in product(range(8),range(8)):
            rows={"a":{},"b":{}}
            for j in range(8):
                # deterministic, varied positive integer joint masses
                rows["ab"[j//4]][tuple(P)[j%4]]=1+(j*j+q*j+r*(j%3))%7
            total=sum(sum(a.values()) for a in rows.values())
            d={a:{k:str(F(v,total)) for k,v in h.items()} for a,h in rows.items()}
            independent(d,solve(d),self);n+=1
        self.assertEqual(n,64)
    def test_single_identity(self):
        r=solve({"a":{"I":1}});self.assertEqual(r["optimized_two_policy"]["worst"],"1")
    def test_invalid_flag_bound(self):
        with self.assertRaises(ValueError):solve({"a":{"I":1},"b":{},"c":{}})
    def test_actual_cli(self):
        p=subprocess.run([sys.executable,"-B","-I",str(HERE/"bellmix.py"),str(HERE/"EXAMPLE.json")],capture_output=True,check=True)
        self.assertEqual(p.stdout,(HERE/"EXAMPLE-RESULT.json").read_bytes())
