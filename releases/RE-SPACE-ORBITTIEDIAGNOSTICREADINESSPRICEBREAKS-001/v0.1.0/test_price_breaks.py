from fractions import Fraction as F
from itertools import product
import unittest
from price_breaks import support,value,breaks
from cost_corners import minimum_cost
class Exact(unittest.TestCase):
 def test_grid(self):
  for u,v,a,b,e in product(range(8),range(8),range(3),range(3),range(4)):
   s=support(u,v,a,b,e)
   points=breaks(s)
   checks=set(points)|{F(1,4),F(1,2),F(1),F(2),F(4)}
   bounds=(F(0),)+points
   checks.update((x+y)/2 for x,y in zip(bounds,bounds[1:]))
   checks.add(bounds[-1]+1)
   for r in checks:
    out=minimum_cost(u,v,r.numerator,r.denominator,a,b,e)
    self.assertEqual(value(s,r),None if out is None else F(out[0],r.denominator))
 def test_exact_switch(self):
  s=support(4,3,2,0,1)
  self.assertEqual(s,((3,3),(4,0)))
  self.assertEqual(breaks(s),(F(3),))
  self.assertEqual([value(s,i) for i in (2,3,4)],[8,12,15])
