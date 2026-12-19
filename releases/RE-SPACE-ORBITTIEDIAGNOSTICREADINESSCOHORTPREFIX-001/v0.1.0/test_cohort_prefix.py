from fractions import Fraction as F
from itertools import product
import unittest
from price_breaks import support
from cohort_schedule import schedule,at
from cohort_prefix import prefix,window,regret
class Exact(unittest.TestCase):
 def test_every_small_window(self):
  for u,v,k,e,n in product(range(5),range(5),range(3),range(3),range(1,7)):
   a=schedule(u,v,k,0,e,F(1,4),4,n)
   if a is None:continue
   _,p=a
   plans=support(u,v,k,0,e)
   for l in range(n+1):
    self.assertEqual(prefix(p,l),tuple(sum(at(p,j)[c] for j in range(l)) for c in (0,1)))
    for h in range(l+1,n+1):
     x=[at(p,i) for i in range(l,h)]
     self.assertEqual(window(p,l,h),tuple(sum(z[c] for z in x) for c in (0,1)))
     self.assertEqual(regret(p,l,h,plans,F(1,4),4),max(sum(r*i+j for i,j in x)/(h-l)-min(r*i+j for i,j in plans) for r in (F(1,4),F(4))))
 def test_large_prefix(self):
  z,p=schedule(3,3,1,0,1,F(1,4),4,10000)
  self.assertEqual(regret(p,0,10000,support(3,3,1,0,1),F(1,4),4),z)
  self.assertEqual(window(p,9999,10000),at(p,9999))
