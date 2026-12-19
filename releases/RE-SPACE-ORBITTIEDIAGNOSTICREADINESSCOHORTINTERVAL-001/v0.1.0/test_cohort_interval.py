from itertools import product
from fractions import Fraction as F
import unittest
from cohort_interval import solve
from cohort_frontier import solve as frontier
class Exact(unittest.TestCase):
 def test_reference(self):
  for u,v,k,e,n,ratios in product(range(6),range(6),range(3),range(4),range(1,5),((F(1,4),F(4)),(F(2),F(2)))):
   args=(u,v,k,0,e,*ratios,n)
   a=solve(*args);b=frontier(*args)
   self.assertEqual(a is None,b is None)
   if b:self.assertEqual(a[:3],b[:3])
 def test_scaling(self):
  self.assertEqual(solve(3,3,1,0,1,F(1,4),F(4),4)[0],F(17,8))
  self.assertEqual(solve(3,3,1,0,1,F(1,4),F(4),400)[0],F(9,5))
