from fractions import Fraction as F
from itertools import product
import unittest
from price_regret import least_regret
class Exact(unittest.TestCase):
 def test_full_grid(self):
  for u,v,a,b,e,bounds in product(range(7),range(7),range(3),range(2),range(5),((F(1,4),F(2)),(F(2),F(4)),(F(1),F(1)))):
   lo,hi=bounds;k=a+b
   plans=[(i,j) for i,j in product(range(u+1),range(v+1)) if max(0,i-k)+max(0,j-k)>e]
   want=None
   if plans:
    A=min(lo*i+j for i,j in plans);B=min(hi*i+j for i,j in plans)
    want=min((max(lo*i+j-A,hi*i+j-B),i+j,i,j) for i,j in plans)
   self.assertEqual(least_regret(u,v,a,b,e,lo,hi),want)
 def test_interior(self):
  self.assertEqual(least_regret(4,4,1,0,3,F(1,4),2),(F(1),6,3,3))
