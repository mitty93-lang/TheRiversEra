from fractions import Fraction as F
from itertools import product,combinations
import unittest
from cohort_schedule import schedule,at
from cohort_triage import groups
from priority_triage import select
from priority_budget_frontier import frontier,budget_for
class Exact(unittest.TestCase):
 def test_all_subsets(self):
  for u,v,k,e,n in product(range(5),range(5),range(3),range(3),range(1,6)):
   z=schedule(u,v,k,0,e,F(1,4),4,n)
   if z is None:continue
   p=z[1]; cases=[at(p,i) for i in range(n)]
   w={(a,b):(a+2*b)%5 for a,b,c in groups(p)};r=F(7,3)
   rows={(sum(r*a+b for a,b in subset),sum(w[a,b] for a,b in subset)) for j in range(n+1) for subset in combinations(cases,j)}
   actual=frontier(p,r,w)
   expected=tuple(sorted(x for x in rows if not any(y!=x and y[0]<=x[0] and y[1]>=x[1] for y in rows)))
   self.assertEqual(actual,expected)
   for target in range(6):
    self.assertEqual(budget_for(actual,target),min((c for c,v in rows if v>=target),default=None))
 def test_worked(self):
  p=(5,3,2,0,3,4,0);w={(3,0):5,(0,3):1}
  f=frontier(p,3,w)
  self.assertEqual([budget_for(f,t) for t in (1,2,3,5,6,7,18)],[3,6,9,9,12,15,None])
  self.assertEqual(select(p,9,3,w)[0],5)
