from itertools import product
from fractions import Fraction as F
import unittest
from cohort_linear import solve
from cohort_interval import solve as quadratic
class Exact(unittest.TestCase):
 def test_reference_grid(self):
  for u,v,k,e,n,ratio in product(range(7),range(7),range(3),range(4),range(1,7),((F(1,4),F(4)),(F(1),F(1)),(F(2),F(3)))):
   args=(u,v,k,0,e,*ratio,n)
   a=solve(*args);b=quadratic(*args)
   self.assertEqual(a is None,b is None)
   if b:self.assertEqual(a[:3],b[:3])
 def test_large_batch(self):
  self.assertEqual(solve(3,3,1,0,1,F(1,4),F(4),10000)[0],F(9,5))
