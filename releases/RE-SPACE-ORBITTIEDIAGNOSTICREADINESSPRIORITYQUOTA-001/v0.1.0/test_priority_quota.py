from fractions import Fraction as F
from itertools import product,combinations
import unittest
from cohort_schedule import schedule,at
from cohort_triage import groups
from priority_quota import select
class Exact(unittest.TestCase):
 def test_explicit_subsets(self):
  for u,v,k,e,n in product(range(5),range(5),range(3),range(3),range(1,6)):
   z=schedule(u,v,k,0,e,F(1,4),4,n)
   if not z:continue
   plan=z[1];cases=[at(plan,i) for i in range(n)]
   w={(a,b):(a+2*b)%5 for a,b,c in groups(plan)}
   key=sorted(w)[-1]
   for m,c,p in product(range(3),range(3),range(4)):
    z=select(plan,F(7,3),w,{key:m},c,p)
    exact=min((sum(F(7,3)*a+b for a,b in s) for t in range(c,n+1) for s in combinations(cases,t) if s.count(key)>=m and sum(w[x] for x in s)>=p),default=None)
    self.assertEqual(None if z is None else z[0],exact)
    if z:
     self.assertGreaterEqual(sum(t for a,b,t in z[1] if (a,b)==key),m)
 def test_case_mix(self):
  p=(5,3,2,0,3,4,0);w={(0,3):1,(3,0):5}
  self.assertEqual(select(p,3,w,{},2,1)[0],6)
  self.assertEqual(select(p,3,w,{(3,0):1},2,1),(12,((0,3,1),(3,0,1))))
  self.assertIsNone(select(p,3,w,{(0,3):3},0,0))
