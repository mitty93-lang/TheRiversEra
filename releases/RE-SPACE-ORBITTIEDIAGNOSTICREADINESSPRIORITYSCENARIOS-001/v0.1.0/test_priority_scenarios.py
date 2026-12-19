from fractions import Fraction as F
from itertools import product,combinations
import unittest
from cohort_schedule import schedule,at
from cohort_triage import groups
from priority_scenarios import select
class Exact(unittest.TestCase):
 def test_literal_scenario_selection(self):
  for u,v,k,e,n in product(range(4),range(4),range(2),range(3),range(1,6)):
   z=schedule(u,v,k,0,e,F(1,4),4,n)
   if not z:continue
   plan=z[1];cases=[at(plan,i) for i in range(n)]
   w={(a,b):(a+2*b)%4 for a,b,c in groups(plan)}
   keys=sorted(w);qkey=keys[-1]
   scenarios=[{keys[0]:2},{keys[-1]:1}]
   for quota,target,score in product(range(2),range(3),range(3)):
    got=select(plan,3,w,{qkey:quota},target,score,scenarios)
    exact=[]
    for count in range(n+1):
     for picked in combinations(cases,count):
      valid=True
      for s in scenarios:
       for m in range(count+1):
        for removal in combinations(range(count),m):
         if any(sum(picked[i]==key for i in removal)>s.get(key,0) for key in keys):continue
         kept=[v for i,v in enumerate(picked) if i not in removal]
         valid &= len(kept)>=target and kept.count(qkey)>=quota and sum(w[x] for x in kept)>=score
      if valid:exact.append(sum(3*a+b for a,b in picked))
    self.assertEqual(None if got is None else got[0],min(exact,default=None))
 def test_mutually_exclusive_losses(self):
  p=(4,2,2,0,3,4,0);w={(0,3):1,(3,0):1}
  self.assertEqual(select(p,3,w,{},2,2,[{(0,3):2},{(3,0):2}])[0],24)
  self.assertIsNone(select(p,3,w,{},2,2,[{(0,3):2,(3,0):2}]))
