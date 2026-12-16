from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json,subprocess,sys,unittest
from orbitriskbox import solve
HERE=Path(__file__).parent
EX=json.loads((HERE/"EXAMPLE.json").read_text())

def direct(case,p,q):
    paths=[(case["start"],case["capacity_j"],False,F(1))]
    for i in range(case["steps"]):
        paths=[(dst,min(case["capacity_j"],reserve-d),failed or d>reserve,w*(F(c)+p*F(x)+q*F(y)))
               for a,reserve,failed,w in paths for s,dst,d,c,x,y in case["outcomes"] if a==s]
    assert sum(row[-1] for row in paths)==1
    return sum(w for _,_,failed,w in paths if failed)

class Qualification(unittest.TestCase):
    def test_cross_term_and_nonempty_unresolved(self):
        r=solve(EX)
        self.assertEqual(r["power_terms"],[[1,1,"1"]])
        a,b=map(F,r["safe_area_enclosure"])
        # integral 1/4 + log(4)/4 is within (1/2, 5/8)
        self.assertLess(a,b)
        self.assertGreater(a,F(1,2))
        self.assertLess(b,F(5,8))
    def test_singleton_boundary(self):
        r=solve(dict(EX,box=[["1/2","1/2"],["1/2","1/2"]]))
        self.assertEqual(r["partition"][0]["status"],"within_limit")
        self.assertEqual(r["partition"][0]["risk_enclosure"],["1/4","1/4"])
    def test_independent_exact_paths_and_refinement(self):
        coeff=[(0,1,0),(0,0,1),(1,-1,0),(1,0,-1),(F(1,2),F(1,4),F(-1,4))]
        count=0
        for (c,p,q),(d,r,s),steps,cap,lo in product(coeff,coeff,range(4),range(3),(0,F(1,4))):
            rows=[[0,0,1,*map(str,(c,p,q))],[0,1,-1,*map(str,(1-c,-p,-q))],
                  [1,0,2,*map(str,(d,r,s))],[1,1,0,*map(str,(1-d,-r,-s))]]
            case=dict(EX,states=2,steps=steps,capacity_j=cap,
                      box=[[str(lo),"1"],["0",str(1-lo)]],outcomes=rows)
            bound=[F(0),F(1)]
            for depth in (0,2):
                ans=solve(dict(case,depth=depth));a,b=map(F,ans["safe_area_enclosure"])
                self.assertTrue(bound[0]<=a<=b<=bound[1]);bound=[a,b]
                for cell in ans["partition"]:
                    (x0,x1),(y0,y1)=[tuple(map(F,v)) for v in cell["box"]]
                    lb,ub=map(F,cell["risk_enclosure"])
                    for x,y in [(x0,y0),(x0,y1),(x1,y0),(x1,y1),((x0+x1)/2,(y0+y1)/2)]:
                        f=direct(case,x,y)
                        self.assertTrue(lb<=f<=ub)
                        self.assertEqual(f,sum(F(c)*x**i*y**j for i,j,c in ans["power_terms"]))
                        if cell["status"]=="within_limit":self.assertLessEqual(f,F(1,4))
                        if cell["status"]=="above_limit":self.assertGreater(f,F(1,4))
            count+=1
        self.assertEqual(count,600)
    def test_nonphysical_corner_rejected(self):
        rows=[r[:] for r in EX["outcomes"]];rows[0][-1]=1
        with self.assertRaises(ValueError):solve(dict(EX,outcomes=rows))
    def test_actual_packaged_cli(self):
        exe=[sys.executable,"-B","-I",str(HERE/"orbitriskbox.py")]
        good=subprocess.run(exe+[str(HERE/"EXAMPLE.json")],capture_output=True,check=True)
        self.assertEqual(good.stdout,(HERE/"EXAMPLE-RESULT.json").read_bytes())
        bad=subprocess.run(exe+[str(HERE/"INVALID.json")],capture_output=True)
        self.assertEqual((bad.returncode,bad.stdout),(2,b""))
