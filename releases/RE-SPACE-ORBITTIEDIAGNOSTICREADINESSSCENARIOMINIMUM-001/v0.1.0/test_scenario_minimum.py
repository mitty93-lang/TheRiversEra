from fractions import Fraction as F
from itertools import product,combinations
import unittest
from cohort_schedule import schedule,at
from cohort_triage import groups
from scenario_core import core
from scenario_minimum import minimum_core
class Exact(unittest.TestCase):
 def test_literal_cardinality(self):
  for u,v,k,e,n in product(range(4),range(4),range(2),range(3),range(1,6)):
   z=schedule(u,v,k,0,e,F(1,4),4,n)
   if z is None:continue
   plan=z[1];cases=[at(plan,i) for i in range(n)]
   w={(a,b):(a+2*b)%4 for a,b,c in groups(plan)}
   keys=sorted(w)
   s=[{keys[0]:1,keys[-1]:1},{keys[0]:2},{keys[-1]:2}]
   for count,score in product(range(3),range(3)):
    def brute(idx):
     active=[s[i] for i in idx] or [{}]
     out=[]
     for j in range(n+1):
      for batch in combinations(cases,j):
       surv=[tuple(max(0,batch.count(key)-v.get(key,0)) for key in keys) for v in active]
       if all(sum(x)>=count and sum(w[k]*t for k,t in zip(keys,x))>=score for x in surv):
        out.append(sum(3*a+b for a,b in batch))
     return min(out,default=None)
    orig=brute(range(len(s)))
    answer,ids=minimum_core(plan,3,w,{},count,score,s)
    self.assertEqual(None if answer is None else answer[0],orig)
    self.assertEqual(brute(ids),orig)
    for m in range(len(ids)):
     self.assertTrue(all(brute(z)!=orig for z in combinations(range(len(s)),m)))
 def test_greedy_is_not_smallest(self):
  plan=(4,2,2,0,3,4,0);w={(0,3):1,(3,0):1}
  rows=[{(0,3):1,(3,0):1},{(0,3):2},{(3,0):2}]
  args=(plan,3,w,{},2,2,rows)
  self.assertEqual(core(*args)[1],(1,2))
  full,ids=minimum_core(*args)
  self.assertEqual((full[0],ids),(24,(0,)))
