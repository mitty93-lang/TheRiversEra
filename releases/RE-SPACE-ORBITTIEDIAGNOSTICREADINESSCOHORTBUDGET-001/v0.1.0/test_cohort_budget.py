from fractions import Fraction as F
from itertools import product
import unittest
from cohort_schedule import schedule,at
from cohort_budget import affordability,affordable_prefix
class Exact(unittest.TestCase):
 def test_literal_budget_crossings(self):
  for u,v,k,e,n in product(range(5),range(5),range(3),range(3),range(1,7)):
   result=schedule(u,v,k,0,e,F(1,4),4,n)
   if not result:continue
   _,plan=result
   for budget in (0,1,2,F(7,2),7,14,40):
    counts=[]
    for price in (F(4),F(1,4)):
     spend=0;verified=0
     for i in range(n):
      a,b=at(plan,i);spend+=price*a+b
      if spend>budget:break
      verified+=1
     counts.append(verified)
    self.assertEqual(affordability(plan,budget,F(1,4),4),tuple(counts))
 def test_boundaries(self):
  plan=(3,1,2,0,3,4,0)
  self.assertEqual(affordability(plan,6,1,3),(2,2))
  self.assertEqual(affordability(plan,9,1,3),(2,3))
  _,big=schedule(3,3,1,0,1,F(1,4),4,10000)
  self.assertEqual(affordable_prefix(big,10**10,4),10000)
