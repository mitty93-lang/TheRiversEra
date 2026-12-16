from fractions import Fraction as F
from itertools import product
from pathlib import Path
import copy,json,subprocess,sys,unittest
from orbitcontinuummoment import solve
from orbitsecondmoment import solve as finite
HERE=Path(__file__).parent
EX=json.loads((HERE/"EXAMPLE.json").read_text())

def direct(s,p):
    paths=[(s["start"],s["capacity_j"],False,F(1))]
    for _ in range(s["steps"]):
        paths=[(b,min(s["capacity_j"],e-d),lost or d>e,w*(F(c)+F(k)*p))
               for a,e,lost,w in paths for x,b,d,c,k in s["outcomes"] if a==x]
    assert sum(w for _,_,_,w in paths)==1
    return sum(w for _,_,lost,w in paths if lost)

class Qualification(unittest.TestCase):
    def test_analytic_golden(self):
        r=solve(EX)
        self.assertEqual(r["third_moment_interval"],["2/9","5/18"])
        self.assertEqual([r[k]["risk"] for k in ("minimum","maximum")],["1/18","1/9"])
    def test_independent_finite_lp_and_weighted_paths(self):
        # A finite independent LP including both analytically constructed
        # extreme points must attain both continuum bounds.
        n=0
        for i,j,h,reverse in product(range(7),range(5),range(4),range(2)):
            m=F(i,6);v=m*m+(m-m*m)*F(j,4)
            model=copy.deepcopy(EX["model"]);model["steps"]=h
            if reverse:model["outcomes"]=[r[:3]+[str(F(r[3])+F(r[4])),str(-F(r[4]))] for r in model["outcomes"]]
            spec={"model":model,"mean":str(m),"second_moment":str(v)}
            f=solve(spec)
            s={F(0),F(1,3),F(2,3),F(1)}
            if 0<m<1:s.update((v/m,(m-v)/(1-m)))
            lp=finite(dict(spec,support=list(map(str,sorted(s)))))
            for k in ("minimum","maximum"):
                self.assertEqual(f[k]["risk"],lp[k]["risk"])
                w=[(F(p),F(q)) for p,q in f[k]["law"]]
                self.assertEqual(sum(q for _,q in w),1)
                self.assertEqual(sum(p*q for p,q in w),m)
                self.assertEqual(sum(p*p*q for p,q in w),v)
                self.assertEqual(sum(direct(model,p)*q for p,q in w),F(f[k]["risk"]))
            n+=1
        self.assertEqual(n,280)
    def test_zero_variance_and_bernoulli_boundary(self):
        narrow=solve(dict(EX,second_moment="1/4"))
        self.assertEqual(narrow["third_moment_interval"],["1/8","1/8"])
        edge=solve(dict(EX,second_moment="1/2"))
        self.assertEqual(edge["third_moment_interval"],["1/2","1/2"])
    def test_infeasible_moments(self):
        with self.assertRaises(ValueError):solve(dict(EX,second_moment="1/5"))
    def test_actual_exact_cli(self):
        c=[sys.executable,"-B","-I",str(HERE/"orbitcontinuummoment.py")]
        self.assertEqual(subprocess.run(c+[str(HERE/"EXAMPLE.json")],capture_output=True,check=True).stdout,(HERE/"EXAMPLE-RESULT.json").read_bytes())
        p=subprocess.run(c+[str(HERE/"INVALID.json")],capture_output=True)
        self.assertEqual((p.returncode,p.stdout),(2,b""))
