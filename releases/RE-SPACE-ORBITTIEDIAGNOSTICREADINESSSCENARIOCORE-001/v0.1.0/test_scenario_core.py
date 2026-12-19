from fractions import Fraction as F
from itertools import product,combinations
import unittest
from cohort_schedule import schedule,at
from cohort_triage import groups
from scenario_core import core
class Exact(unittest.TestCase):
 def test_literal_core_property(self):
  for u,v,k,e,n in product(range(4),range(4),range(2),range(3),range(1,6)):
   z=schedule(u,v,k,0,e,F(1,4),4,n)
   if not z:continue
   p=z[1];cases=[at(p,i) for i in range(n)]
   w={(a,b):(a+2*b)%4 for a,b,c in groups(p)}
   keys=sorted(w)
   s=[{keys[0]:1},{keys[-1]:2},{keys[-1]:1},{}]
   for count,score in product(range(3),range(4)):
    out,kept=core(p,3,w,{},count,score,s)
    def brute(idx):
     scenarios=[s[i] for i in idx] or [{}]
     feasible=[]
     for j in range(n+1):
      for batch in combinations(cases,j):
       surv=[tuple(max(0,batch.count(key)-v.get(key,0)) for key in keys) for v in scenarios]
       if all(sum(x)>=count and sum(w[k]*t for k,t in zip(keys,x))>=score for x in surv):
        feasible.append(sum(3*a+b for a,b in batch))
     return min(feasible,default=None)
    target=brute(range(len(s)))
    self.assertEqual(None if out is None else out[0],target)
    self.assertEqual(brute(kept),target)
    for i in kept:self.assertNotEqual(brute([j for j in kept if j!=i]),target)
 def test_incomparable_but_irrelevant_to_cost(self):
  p=(4,2,2,0,3,4,0);w={(0,3):1,(3,0):5}
  out,keep=core(p,3,w,{},1,5,[{(0,3):2},{(3,0):1}])
  self.assertEqual(keep,(1,))
  self.assertEqual(out[0],18)
