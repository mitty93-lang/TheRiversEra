from fractions import Fraction as F
from itertools import product,combinations
import unittest
from cohort_schedule import schedule,at
from cohort_triage import groups
from priority_coverage import frontier,minimum_budget,best_priority
class Check(unittest.TestCase):
 def test_all_literal_subsets(self):
  for u,v,k,e,n in product(range(5),range(5),range(3),range(3),range(1,6)):
   z=schedule(u,v,k,0,e,F(1,4),4,n)
   if z is None:continue
   plan=z[1];cases=[at(plan,i) for i in range(n)]
   w={(a,b):(a+2*b)%5 for a,b,c in groups(plan)};r=F(7,3)
   truth=[(sum(r*a+b for a,b in ss),len(ss),sum(w[a,b] for a,b in ss)) for j in range(n+1) for ss in combinations(cases,j)]
   f=frontier(plan,r,w)
   for count,score,B in product(range(4),(0,1,3,5),(0,6,9,12)):
    self.assertEqual(minimum_budget(f,count,score),min((p for p,j,s in truth if j>=count and s>=score),default=None))
    self.assertEqual(best_priority(f,B,count),max((s for p,j,s in truth if p<=B and j>=count),default=None))
 def test_worked(self):
  f=frontier((5,3,2,0,3,4,0),3,{(3,0):5,(0,3):1})
  self.assertEqual(best_priority(f,9,1),5)
  self.assertEqual(best_priority(f,9,2),2)
  self.assertEqual(minimum_budget(f,2,5),12)
