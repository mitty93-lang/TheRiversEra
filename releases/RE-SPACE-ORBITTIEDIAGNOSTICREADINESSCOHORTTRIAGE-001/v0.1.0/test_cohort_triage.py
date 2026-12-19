from fractions import Fraction as F
from itertools import product,combinations
import unittest
from cohort_schedule import schedule,at
from cohort_budget import affordability
from cohort_triage import triage
class Exact(unittest.TestCase):
 def test_all_subsets(self):
  lo,hi=F(1,4),F(4)
  for u,v,k,e,n in product(range(5),range(5),range(3),range(3),range(1,7)):
   s=schedule(u,v,k,0,e,lo,hi,n)
   if s is None:continue
   plan=s[1]; cases=[at(plan,i) for i in range(n)]
   for B in (0,3,6,F(15,2),12,35):
    for result,p in zip(triage(plan,B,lo,hi),(hi,lo)):
     costs=[p*a+b for a,b in cases]
     exact=max(j for j in range(n+1) if any(sum(x)<=B for x in combinations(costs,j)))
     self.assertEqual(sum(t for a,b,t in result),exact)
     self.assertLessEqual(sum((p*a+b)*t for a,b,t in result),B)
 def test_reordering_helps(self):
  plan=(5,3,2,0,3,4,0)
  self.assertEqual(affordability(plan,6,1,3),(1,2))
  self.assertEqual(tuple(sum(t for a,b,t in x) for x in triage(plan,6,1,3)),(2,2))
