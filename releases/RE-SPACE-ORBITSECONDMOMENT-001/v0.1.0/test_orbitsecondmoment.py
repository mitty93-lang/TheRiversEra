from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json,subprocess,sys,unittest
from orbitsecondmoment import solve
HERE=Path(__file__).parent
EX=json.loads((HERE/"EXAMPLE.json").read_text())
X=[F(i,3) for i in range(4)]

def direct(s,p):
    paths=[(s["start"],s["capacity_j"],False,F(1))]
    for _ in range(s["steps"]):
        paths=[(b,min(s["capacity_j"],e-d),lost or d>e,w*(F(c)+F(m)*p))
               for a,e,lost,w in paths for x,b,d,c,m in s["outcomes"] if a==x]
    assert sum(w for _,_,_,w in paths)==1
    return sum(w for _,_,lost,w in paths if lost)

class Qualification(unittest.TestCase):
    def test_fixture_strictly_tighter(self):
        r=solve(EX)
        l,h=map(F,r["mean_only_enclosure"])
        a,b=F(r["minimum"]["risk"]),F(r["maximum"]["risk"])
        self.assertTrue(l<a<=b<h)
    def test_independent_affine_line_oracle(self):
        n=0
        for a,b,c in product(range(5),repeat=3):
            if a+b+c>4:continue
            weights=[F(t,4) for t in (a,b,c,4-a-b-c)]
            # On this equally spaced support the solution fiber equals base + t*(-1,3,-3,1).
            direction=(-1,3,-3,1)
            lower=max(-w/z for w,z in zip(weights,direction) if z>0)
            upper=min(-w/z for w,z in zip(weights,direction) if z<0)
            mean=sum(x*w for x,w in zip(X,weights));second=sum(x*x*w for x,w in zip(X,weights))
            for forward,h,cap in product((False,True),range(4),range(3)):
                model=dict(EX["model"],steps=h,capacity_j=cap)
                if forward:model["outcomes"]=[r[:3]+[str(F(r[3])+F(r[4])),str(-F(r[4]))] for r in model["outcomes"]]
                r=solve({"model":model,"support":list(map(str,X)),"mean":str(mean),"second_moment":str(second)})
                vals=[direct(model,x) for x in X]
                ends=sorted(sum((w+t*z)*y for w,z,y in zip(weights,direction,vals)) for t in (lower,upper))
                for k,e in zip(("minimum","maximum"),ends):
                    law=[(F(x),F(w)) for x,w in r[k]["weights"]]
                    self.assertEqual(F(r[k]["risk"]),e)
                    self.assertEqual(sum(w for x,w in law),1)
                    self.assertEqual(sum(x*w for x,w in law),mean)
                    self.assertEqual(sum(x*x*w for x,w in law),second)
                    self.assertEqual(sum(w*direct(model,x) for x,w in law),e)
                n+=1
        self.assertEqual(n,840)
    def test_second_moment_consistent_continuum_not_support(self):
        with self.assertRaises(ValueError):solve(dict(EX,support=[0,1],second_moment="1/3"))
    def test_boundary_unique_support(self):
        r=solve(dict(EX,mean=0,second_moment=0))
        self.assertEqual(r["maximum"]["weights"],[["0","1"]])
    def test_actual_cli(self):
        c=[sys.executable,"-B","-I",str(HERE/"orbitsecondmoment.py")]
        self.assertEqual(subprocess.run(c+[str(HERE/"EXAMPLE.json")],capture_output=True,check=True).stdout,(HERE/"EXAMPLE-RESULT.json").read_bytes())
        p=subprocess.run(c+[str(HERE/"INVALID.json")],capture_output=True)
        self.assertEqual((p.returncode,p.stdout),(2,b""))
