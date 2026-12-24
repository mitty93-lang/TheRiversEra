import json
import math
import subprocess
import sys
import unittest
from fractions import Fraction as F
from pathlib import Path
from curve import compute

P=[[0,0],[1,3],[3,1],[4,0]]

def bernstein(p,t):
    n=len(p)-1
    return tuple(sum(F(x[k])*math.comb(n,j)*t**j*(1-t)**(n-j) for j,x in enumerate(p)) for k in range(2))

class Tests(unittest.TestCase):
    def test_independent_reference(self):
        for p in (P, [[1,2],[1,2]], [[0,4],[2,3],[7,2]]):
            for j in range(11):
                t=F(j,10)
                r=compute(dict(points=p,t=str(t)))
                self.assertEqual(tuple(map(F,r["point"])),bernstein(p,t))
    def test_reparameterization(self):
        t=F(2,5)
        r=compute(dict(points=P,t=str(t)))
        for u in [F(i,10) for i in range(11)]:
            self.assertEqual(bernstein(r["left_controls"],u),bernstein(P,t*u))
            self.assertEqual(bernstein(r["right_controls"],u),bernstein(P,t+(1-t)*u))
    def test_tangent(self):
        for t in [0,1]:
            r=compute(dict(points=P,t=t))
            self.assertEqual(r["tangent"],["3","9"] if t==0 else ["3","-3"])
        self.assertEqual(compute(dict(points=P,t="1/2"))["tangent"],["9/2","-3/2"])
    def test_enclosure(self):
        r=compute(dict(points=P,t="2/5"))
        for part in ("left","right"):
            l,m,h,n=map(F,r[part+"_enclosure"])
            for i in range(21):
                x,y=bernstein(r[part+"_controls"],F(i,20))
                self.assertTrue(l<=x<=h and m<=y<=n)
    def test_invalid(self):
        for p,t in [(P,"2"),(P,False),(P,"1/0"),(P,.5),([[1],[2]],0)]:
            with self.assertRaises((ValueError,ZeroDivisionError)):
                compute(dict(points=p,t=t))
    def test_exact_cli(self):
        d=Path(__file__).parent
        got=subprocess.check_output([sys.executable,str(d/"curve.py"),str(d/"example.json")])
        self.assertEqual(json.loads(got),json.loads((d/"EXPECTED.json").read_text()))

if __name__=="__main__":
    unittest.main()
