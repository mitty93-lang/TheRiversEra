from fractions import Fraction as F
from itertools import product
from pathlib import Path
import copy,json,subprocess,sys,unittest
from orbitmomentlaw import solve
HERE=Path(__file__).parent
EX=json.loads((HERE/"EXAMPLE.json").read_text())

def direct(s,p):
    paths=[(s["start"],s["capacity_j"],False,F(1))]
    for _ in range(s["steps"]):
        paths=[(b,min(s["capacity_j"],e-d),lost or d>e,w*(F(c)+F(m)*p))
               for a,e,lost,w in paths for x,b,d,c,m in s["outcomes"] if a==x]
    assert sum(w for _,_,_,w in paths)==1
    return sum(w for _,_,lost,w in paths if lost)

class Qualification(unittest.TestCase):
    def test_plugin_not_an_expectation(self):
        r=solve(EX)
        self.assertEqual(r["risk_at_mean"],"1/8")
        self.assertEqual(r["minimum"]["expected_risk"],"0")
        self.assertEqual(r["maximum"]["expected_risk"],"3/32")
    def test_independent_grid_probability_laws(self):
        affine=[(0,1),(1,-1),("1/2",0),("1/4","1/2")]
        support=[F(0),F(1,2),F(1)]
        # For these supports and eighth means each admissible two-point
        # mixture has eighth-quantized masses, so whole-grid checks include extremes.
        n=0
        for (a,b),(c,d),h,mean in product(affine,affine,range(4),range(9)):
            s=copy.deepcopy(EX)
            s["support"]=list(map(str,support));s["mean"]=str(F(mean,8))
            rows=[[0,0,1,a,b],[0,1,-1,str(1-F(a)),str(-F(b))],
                  [1,0,1,c,d],[1,1,0,str(1-F(c)),str(-F(d))]]
            s["model"]=dict(s["model"],states=2,start=0,capacity_j=1,steps=h,outcomes=rows)
            vals=[direct(s["model"],p) for p in support]
            scores=[]
            for i in range(9):
                for j in range(9-i):
                    k=8-i-j
                    if j+2*k==2*mean:scores.append((i*vals[0]+j*vals[1]+k*vals[2])/8)
            r=solve(s)
            for label,expected in (("minimum",min(scores)),("maximum",max(scores))):
                weights=[(F(x),F(w)) for x,w in r[label]["weights"]]
                self.assertEqual(sum(w for _,w in weights),1)
                self.assertEqual(sum(x*w for x,w in weights),F(mean,8))
                self.assertEqual(F(r[label]["expected_risk"]),expected)
                self.assertEqual(sum(w*direct(s["model"],x) for x,w in weights),expected)
            n+=1
        self.assertEqual(n,576)
    def test_singleton_boundary(self):
        r=solve(dict(EX,support=["1/2"]))
        self.assertEqual(r["minimum"],r["maximum"])
        self.assertEqual(r["maximum"]["expected_risk"],"1/8")
    def test_invalid_mean(self):
        with self.assertRaises(ValueError):solve(dict(EX,mean="2"))
    def test_actual_cli(self):
        cmd=[sys.executable,"-B","-I",str(HERE/"orbitmomentlaw.py")]
        r=subprocess.run(cmd+[str(HERE/"EXAMPLE.json")],capture_output=True,check=True)
        self.assertEqual(r.stdout,(HERE/"EXAMPLE-RESULT.json").read_bytes())
        r=subprocess.run(cmd+[str(HERE/"INVALID.json")],capture_output=True)
        self.assertEqual((r.returncode,r.stdout),(2,b""))
