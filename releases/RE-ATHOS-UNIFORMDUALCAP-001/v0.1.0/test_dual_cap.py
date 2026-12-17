from fractions import Fraction as F
from itertools import product
import json,subprocess,sys,unittest
from dual_cap import solve

class Test(unittest.TestCase):
    def test_independent_tail_simplex(self):
        n=0
        for a,b,z,k,j in product(range(1,5),range(1,5),(-3,2),range(1,6),range(1,4)):
            H=z+a+b;w=min(a,b);pc=F(k*w*w,12*a*b);ec=F(j*w**3,24*a*b)
            r=solve([(z,z+a),(0,b)],pc,ec,17)
            l,u=[F(r[e]["threshold"]) for e in ("lower","upper")]
            self.assertGreaterEqual(l,H-w)
            self.assertLessEqual(u-l,F(a+b,2**17))
            for label,t in [("lower",l),("upper",u)]:
                g=H-t;p=g*g/F(2*a*b);s=g**3/F(6*a*b)
                self.assertEqual([r[label]["probability"],r[label]["expected_excess"]],list(map(str,(p,s))))
                self.assertEqual(r[label]["violated"],[c for c,d,e in [("probability",p,pc),("expected_excess",s,ec)] if d>e])
            self.assertFalse(r["upper"]["violated"])
            if l<u:self.assertTrue(r["lower"]["violated"])
            n+=1
        self.assertEqual(n,480)
    def test_cli_and_swapped_binding(self):
        v=json.loads(subprocess.check_output([sys.executable,"-I","-B","dual_cap.py","EXAMPLE.json"]))
        self.assertTrue(v["exact"]);self.assertEqual(v["upper"]["threshold"],"7/4")
        q=solve([(0,1),(0,1)],"1/8","1/12",12);self.assertEqual(q["upper"]["threshold"],"3/2")
        self.assertEqual(solve([(0,1)],"0","1",12)["upper"]["threshold"],"1")
if __name__=="__main__":unittest.main()
