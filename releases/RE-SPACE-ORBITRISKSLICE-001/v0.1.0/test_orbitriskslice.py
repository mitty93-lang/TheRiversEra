from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json,subprocess,sys,unittest
from orbitriskslice import solve,extrema
HERE=Path(__file__).parent
EX=json.loads((HERE/"EXAMPLE.json").read_text())

def reference(case,p,q):
    paths=[(case["start"],case["capacity_j"],False,F(1))]
    for _ in range(case["steps"]):
        paths=[(b,min(case["capacity_j"],e-d),lost or d>e,w*(F(c)+F(x)*p+F(y)*q))
               for at,e,lost,w in paths for a,b,d,c,x,y in case["outcomes"] if a==at]
    assert sum(w for _,_,_,w in paths)==1
    return sum(w for _,_,lost,w in paths if lost)

class Qualification(unittest.TestCase):
    def test_correlated_triangle_sharp_witness(self):
        r=solve(EX)
        self.assertEqual(r["power_terms"],[[1,1,"1"]])
        self.assertEqual(r["minimum"]["risk"],"0")
        self.assertEqual(r["maximum"],{"risk":"1/4","parameter":["1/2","1/2"],"kind":"edge stationary"})
        self.assertEqual(r["unit_square_comparator_maximum"],"1")
    def test_stationary_interior_and_singular_ridge(self):
        box=[(F(a),F(b)) for a,b in ((0,0),(1,0),(1,1),(0,1))]
        for j,k in [(1,"interior stationary"),(0,"edge stationary")]:
            lo,_,_=extrema({(2,0):F(1),(0,2):F(j),(1,0):F(-1),(0,1):F(-j)},box)
            self.assertEqual(lo["kind"],k)
    def test_independent_paths_and_attainable_bounds(self):
        laws=[(0,1,0),(0,0,1),(1,-1,0),(1,0,-1)]
        pts=[F(i,8) for i in range(9)]
        count=0
        for (a,b,c),(d,e,f),steps,cap,box in product(laws,laws,range(3),range(2),range(2)):
            rows=[[0,0,1,a,b,c],[0,1,-1,1-a,-b,-c],[1,0,2,d,e,f],[1,1,0,1-d,-e,-f]]
            poly=EX["polygon"] if box==0 else [[0,0],[1,0],[1,1],[0,1]]
            model=dict(EX,states=2,steps=steps,capacity_j=cap,polygon=poly,outcomes=rows)
            r=solve(model); low=F(r["minimum"]["risk"]); high=F(r["maximum"]["risk"])
            for k in ("minimum","maximum"):
                p,q=map(F,r[k]["parameter"]);self.assertEqual(reference(model,p,q),F(r[k]["risk"]))
            for p,q in product(pts,repeat=2):
                if box==0 and p+q>1:continue
                v=reference(model,p,q)
                self.assertTrue(low<=v<=high)
                self.assertEqual(v,sum(F(t)*p**i*q**j for i,j,t in r["power_terms"]))
            count+=1
        self.assertEqual(count,192)
    def test_clockwise_rejected(self):
        with self.assertRaises(ValueError):solve(dict(EX,polygon=EX["polygon"][::-1]))
    def test_actual_packaged_cli(self):
        cmd=[sys.executable,"-B","-I",str(HERE/"orbitriskslice.py")]
        r=subprocess.run(cmd+[str(HERE/"EXAMPLE.json")],capture_output=True,check=True)
        self.assertEqual(r.stdout,(HERE/"EXAMPLE-RESULT.json").read_bytes())
        r=subprocess.run(cmd+[str(HERE/"INVALID.json")],capture_output=True)
        self.assertEqual((r.returncode,r.stdout),(2,b""))
