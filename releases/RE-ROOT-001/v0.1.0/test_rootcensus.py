from fractions import Fraction as F
import itertools,json,subprocess,sys,unittest
from rootcensus import count

def build(roots):
    p=[1]
    for r in roots:p=[x-r*y for x,y in zip(p+[0],[0]+p)]
    return p

class Tests(unittest.TestCase):
    def test_independent_constructed_real_factors(self):
        for roots in itertools.product(range(-2,3),repeat=3):
            p=build(roots)
            for k in range(-3,3):
                a,b=F(k)+F(1,2),F(k)+F(3,2)
                self.assertEqual(count(p,a,b)["distinct_open_interval_roots"],len({r for r in roots if a<r<b}))
    def test_two_irrational(self): self.assertEqual(count([1,0,-2],-2,2)["distinct_open_interval_roots"],2)
    def test_nonreal(self):self.assertEqual(count([1,0,1],-5,5)["distinct_open_interval_roots"],0)
    def test_constants(self):self.assertEqual(count([0,3],-1,1)["distinct_open_interval_roots"],0)
    def test_invalid(self):
        for a,b,p in [(0,1,[1,0]),(2,1,[1,0]),(0,1,[0])]:
            with self.assertRaises(ValueError):count(p,a,b)
    def test_cli(self):
        a=json.loads(subprocess.check_output([sys.executable,"-B","rootcensus.py","-2","2","1","0","-2"]))
        self.assertEqual(a["distinct_open_interval_roots"],2)
