from fractions import Fraction as F
from itertools import product
import json,subprocess,sys,unittest
from excess_inverse import solve
class Tests(unittest.TestCase):
    def test_direct_integrals_bracket(self):
        n=0
        for a,b,z,k in product(range(1,6),range(1,6),(-2,0,3),range(1,7)):
            pairs=[(z,z+a),(0,b)];H=z+a+b;w=min(a,b)
            c=F(w**3,6*a*b)*F(k,7)
            r=solve(pairs,c,18);l,h=map(F,(r["lower"],r["upper"]))
            # Independent triangular tail volume, integrated once.
            def direct(t):return (H-t)**3/F(6*a*b)
            self.assertGreaterEqual(l,H-w);self.assertLessEqual(h,H)
            if l!=h:self.assertGreater(direct(l),c)
            else:self.assertEqual(direct(l),c)
            self.assertLessEqual(direct(h),c)
            self.assertEqual((str(direct(l)),str(direct(h))),(r["risk_lower"],r["risk_upper"]))
            self.assertLessEqual(h-l,F(a+b,2**18));n+=1
        self.assertEqual(n,450)
    def test_endpoints_and_cli(self):
        self.assertEqual(solve([(0,2)],"0",12)["upper"],"2");self.assertEqual(solve([(3,5)],"1",12)["upper"],"3")
        x=json.loads(subprocess.check_output([sys.executable,"-I","-B","excess_inverse.py","EXAMPLE.json"]))
        self.assertTrue(x["exact"]);self.assertEqual((x["lower"],x["upper"]),("3/2","3/2"))
if __name__=="__main__":unittest.main()
