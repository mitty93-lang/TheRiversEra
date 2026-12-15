from itertools import product
from fractions import Fraction as F
import unittest
from retentionloop import solve

def polygon_oracle(steps,C):
    # Enumerate forward saturation branches. For each branch solve exact 1-D inequalities.
    for clip in product((False,True), repeat=len(steps)):
        lo=F(0);hi=F(C);a=F(1);b=F(0)
        def ge(p,q):
            nonlocal lo,hi
            if p>0: lo=max(lo,-q/p)
            elif p<0: hi=min(hi,-q/p)
            elif q<0: lo,hi=F(1),F(0)
        for (r,d),c in zip(steps,clip):
            a,b=r*a,r*b+d
            if c: ge(a,b-C);a,b=F(0),F(C)
            else: ge(a,b);ge(-a,C-b)
        ge(a-1,b)
        if lo<=hi:return True
    return False

class Tests(unittest.TestCase):
 def test_oracle(self):
    values=list(product((F(1,2),F(1)),range(-1,2)))
    for n in range(1,4):
     for steps in product(values,repeat=n):
      for cap in range(4):
       got=solve(dict(steps=[[str(a),d] for a,d in steps],capacity_wh=cap))
       self.assertEqual(got['feasible'],polygon_oracle(steps,cap))
 def test_boundaries(self):
    r=solve(dict(steps=[['9/10',-50],['4/5',80]],capacity_wh=60))
    self.assertEqual(r['minimum_capacity_wh'],'500/9')
    self.assertEqual(r['storage_wh'],['500/9','0','500/9'])
    self.assertFalse(solve(dict(steps=[['1/2',-5],[1,5]],capacity_wh=None))['feasible'])
    self.assertEqual(solve(dict(steps=[[1,-1],[1,2],[1,-1]],capacity_wh=None))['minimum_capacity_wh'],'2')
    self.assertTrue(solve(dict(steps=[['1/2',0]],capacity_wh=0))['feasible'])
 def test_invalid(self):
    for a in (0,2,0.5):
      with self.assertRaises(ValueError):solve(dict(steps=[[a,1]],capacity_wh=4))
