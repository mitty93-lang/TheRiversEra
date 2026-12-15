from fractions import Fraction as F
from itertools import product
import unittest
from pauliinverse import bounds
def grid(n):
    for i in range(n+1):
     for x in range(n-i+1):
      for y in range(n-i-x+1):
       yield tuple(F(k,n) for k in (i,x,y,n-i-x-y))
class Cases(unittest.TestCase):
 def test_grid(self):
    # Use all quarter-aligned intervals chosen from this predetermined subset.
    intervals=[(F(0),F(1)),(F(1,4),F(3,4)),(F(1,2),F(1,2)),(F(3,4),F(1))]
    population=list(grid(8))
    for xyz in product(intervals,repeat=3):
     r=bounds(dict(zip('XYZ',[list(map(str,p)) for p in xyz])))
     pts=[p for p in population if all(lo<=p[0]+p[i]<=hi for i,(lo,hi) in enumerate(xyz,1))]
     self.assertEqual(r['feasible'],bool(pts))
     if pts:
      for i,k in enumerate('IXYZ'):
       for side,fn in [('minimum',min),('maximum',max)]:
        record=r['probabilities'][k][side];w=list(map(F,record['pauli']))
        self.assertEqual(F(record['value']),fn(p[i] for p in pts))
        self.assertEqual((sum(w),w[i]),(1,F(record['value'])))
        self.assertTrue(all(lo<=w[0]+w[j]<=hi for j,(lo,hi) in enumerate(xyz,1)))
 def test_degenerate_missing(self):
    self.assertEqual(bounds({})['vertex_count'],4)
    exact=bounds({'X':[1,1],'Y':[1,1],'Z':[1,1]})
    self.assertEqual(exact['vertex_count'],1)
    self.assertEqual(exact['probabilities']['I']['maximum']['value'],'1')
    self.assertFalse(bounds({'X':[0,0],'Y':[0,0],'Z':[0,0]})['feasible'])
 def test_invalid(self):
    with self.assertRaises(ValueError):bounds({'X':['3/4','1/2']})
