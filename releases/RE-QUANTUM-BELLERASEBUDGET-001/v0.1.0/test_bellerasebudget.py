from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json,subprocess,sys,unittest
from bellerasebudget import solve
HERE=Path(__file__).parent
EX=json.loads((HERE/"EXAMPLE.json").read_text())
P={"I":((1,0),(0,1)),"X":((0,1),(1,0)),"Z":((1,0),(0,-1)),"Y":((0,-1j),(1j,0))}
S=[(1,1),(1,0),(1,1j)]
def overlap(q,p,s):
    mv=lambda a,x:[sum(u*v for u,v in zip(row,x)) for row in a]
    t=sum(complex(x).conjugate()*y for x,y in zip(s,mv(P[q],mv(P[p],s))))
    return F(int(t.real)**2+int(t.imag)**2,sum(int(abs(x))**2 for x in s)**2)
O={(a,p,i):overlap(a,p,s) for a,p,(i,s) in product(P,P,enumerate(S))}
def direct(spec,den):
    flags=tuple(sorted(spec["joint"])); e=F(spec["loss_budget"])
    rows=[(j,p,int(den*F(spec["joint"][f].get(p,0)))) for j,f in enumerate(flags) for p in P]
    cap=int(e*den)
    def allocations(i,b):
        if i==len(rows):yield ();return
        for w in range(min(rows[i][2],b)+1):
            for rest in allocations(i+1,b-w):yield (w,)+rest
    loss=list(allocations(0,cap))
    scores={}
    for policy in product(P,repeat=len(flags)+1):
        no=[sum(w*O[policy[j],p,i] for j,p,w in rows) for i in range(3)]
        gap=[[O[policy[-1],p,i]-O[policy[j],p,i] for j,p,w in rows] for i in range(3)]
        robust=min(no[i]+sum(a*b for a,b in zip(l,gap[i])) for l in loss for i in range(3))/den
        nominal=min(no[i]+sum(e*w*b for (_,_,w),b in zip(rows,gap[i])) for i in range(3))/den
        scores[policy]=robust,nominal
    return scores

def verify(test,s,den):
    r=solve(s); direct_scores=direct(s,den)
    for key,axis in (("robust_policy",0),("independent_loss_policy",1)):
        x=r[key];p=tuple(x["correct"][f] for f in sorted(s["joint"]))+(x["fallback"],)
        vals=[F(x[k]) for k in ("robust_up_to_budget","independent_at_budget")]
        test.assertEqual(tuple(vals),direct_scores[p]);test.assertEqual(vals[axis],max(v[axis] for v in direct_scores.values()))

class Qualification(unittest.TestCase):
    def test_synthetic_loss_gap(self):
        verify(self,EX,20)
        x=solve(EX); n=x["independent_loss_policy"]
        self.assertEqual([x["robust_policy"]["robust_up_to_budget"],n["independent_at_budget"],n["robust_up_to_budget"]],["1/2","31/50","9/20"])
    def test_independent_allocation_and_statevector_cases(self):
        for i in range(24):
            z=[0]*8
            for k in range(4):z[(i*(k+1)+k*k+i//5)%8]+=1
            s={"joint":{f:{p:str(F(z[4*j+k],4)) for k,p in enumerate(P)} for j,f in enumerate("ab")},
               "loss_budget":str(F(i%5,4))}
            verify(self,s,4)
    def test_zero_loss_equals_nominal(self):
        r=solve(dict(EX,loss_budget=0))
        self.assertEqual(r["robust_policy"]["robust_up_to_budget"],r["independent_loss_policy"]["independent_at_budget"])
    def test_invalid_loss(self):
        with self.assertRaises(ValueError):solve(dict(EX,loss_budget=2))
    def test_actual_cli(self):
        p=subprocess.run([sys.executable,"-B","-I",str(HERE/"bellerasebudget.py"),str(HERE/"EXAMPLE.json")],capture_output=True,check=True)
        self.assertEqual(p.stdout,(HERE/"EXAMPLE-RESULT.json").read_bytes())
