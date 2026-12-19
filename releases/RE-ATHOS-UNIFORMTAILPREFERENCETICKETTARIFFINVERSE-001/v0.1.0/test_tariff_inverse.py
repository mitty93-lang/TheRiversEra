from itertools import product
import unittest
from tariff_inverse import minimum_price
class Exact(unittest.TestCase):
 def test_literal(self):
  for k,n,e,b in product(range(2,6),range(6,16),(1,2),((1,3),(3,1),(2,2),(1,4,2))):
   v=[]
   for a in product(range(11),repeat=len(b)):
    valid=True
    for j in range(len(b)+2):
     total=n+j*e+k*sum(a[:max(0,j-1)])
     if 10*k*(total//k)<9*total:valid=False;break
    if valid:v.append(sum(x*y for x,y in zip(a,b)))
   self.assertEqual(minimum_price(k,n,e,b),min(v,default=None))
 def test_worked(self):
  self.assertEqual([minimum_price(4,n,1,(3,1)) for n in (12,16,20,24)],[8,5,2,1])
