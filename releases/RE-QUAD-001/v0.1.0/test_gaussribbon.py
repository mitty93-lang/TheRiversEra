import json
from fractions import Fraction as F
import math
import subprocess
import sys
import unittest
from gaussribbon import evaluate, number

class Tests(unittest.TestCase):
    def test_degree_five(self):
        for a in range(-4,5):
            for b in range(a+1,6):
                for degree in range(6):
                    expected=F(b**(degree+1)-a**(degree+1),degree+1)
                    self.assertEqual(F(evaluate(F(a),F(b),[0]*degree+[1],3)["quadrature"]),expected)
    def test_degree_six(self):
        c=[0]*6+[1]
        self.assertEqual(evaluate(F(-1),F(1),c,1)["signed_error"],"-8/175")
        self.assertEqual(F(evaluate(F(-1),F(1),c,2)["signed_error"]),-F(8,175)/64)
    def test_direct_float_nodes(self):
        c=[2,0,-7,0,3,0,3,0,0,2]
        for k in (1,2,7):
            w=2/k
            got=0
            for j in range(k):
                for node,weight in [(-math.sqrt(.6),5/9),(0,8/9),(math.sqrt(.6),5/9)]:
                    x=-.5+(j+.5)*w+w/2*node
                    got+=w/2*weight*sum(v*x**i for i,v in enumerate(c))
            out=evaluate(-F(1,2),F(3,2),c,k)
            self.assertAlmostEqual(float(F(out["quadrature"])),got,places=12)
    def test_reject(self):
        for s in ("1e2","1/2","NaN","1_0","0.1234567890123"):
            with self.assertRaises(ValueError): number(s)
        for a,b,c,k in [(F(1),F(0),[1],1),(F(1),F(1),[1],1),(F(0),F(1),[],1),(F(0),F(1),[1],201)]:
            with self.assertRaises(ValueError): evaluate(a,b,c,k)
    def test_cli(self):
        c=[sys.executable,"gaussribbon.py","-1","1","0,0,0,0,0,0,1"]
        out=subprocess.check_output(c,text=True)
        self.assertEqual(json.loads(out)["quadrature"],"6/25")
        p=subprocess.run(c+["--panels","0"],capture_output=True)
        self.assertEqual(p.returncode,2)

if __name__=="__main__": unittest.main()
