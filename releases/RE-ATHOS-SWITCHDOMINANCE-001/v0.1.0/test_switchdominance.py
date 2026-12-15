from fractions import Fraction as F
from itertools import product
import unittest
from switchdominance import solve

class Exact(unittest.TestCase):
    def test_grid_and_witness(self):
        for a,b,c,d in product((1,2,3),repeat=4):
            x=dict(scores=[[0,a,c],[1,b,d]],prior=['1/5','4/5'],cost=[1,1])
            r=solve(x);expected=F(r['worst_loss'])
            def err(s):
                return (F(1),F(0)) if s==0 else (F(b,a+b),F(c,c+d)) if s==1 else (F(0),F(1))
            fa,fn=err(r['threshold_a']); ga,gn=err(r['threshold_b']);w=F(r['probability_b'])
            calc=lambda a,b:max((1-p)*a+p*b for p in [F(1,5),F(4,5)])
            self.assertEqual(expected,calc((1-w)*fa+w*ga,(1-w)*fn+w*gn))
            grid=min(calc(sum(F(z,16)*err(s)[0] for z,s in zip((i,j,16-i-j),(0,1,None))),sum(F(z,16)*err(s)[1] for z,s in zip((i,j,16-i-j),(0,1,None)))) for i in range(17) for j in range(17-i))
            self.assertTrue(0<=grid-expected<=F(1,16))
    def test_uninformative(self):
        r=solve(dict(scores=[[0,9,9],[1,1,1]],prior=['1/10','9/10'],cost=[1,1]));self.assertEqual(r['deterministic_worst_loss'],'41/50');self.assertEqual(r['worst_loss'],'1/2')
