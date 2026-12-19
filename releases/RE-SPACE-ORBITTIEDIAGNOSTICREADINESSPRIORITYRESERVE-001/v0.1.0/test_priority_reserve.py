from fractions import Fraction as F
from itertools import product,combinations
import unittest
from cohort_schedule import schedule,at
from cohort_triage import groups
from priority_reserve import select
class Exact(unittest.TestCase):
 def test_every_admissible_loss(self):
  for u,v,k,e,n in product(range(4),range(4),range(2),range(3),range(1,6)):
   z=schedule(u,v,k,0,e,F(1,4),4,n)
   if not z:continue
   plan=z[1];cases=[at(plan,i) for i in range(n)]
   w={(a,b):(a+2*b)%4 for a,b,c in groups(plan)}
   key=sorted(w)[-1]
   for q,c,p,d in product(range(2),range(2),range(3),range(3)):
    got=select(plan,3,w,{key:q},c,p,d); good=[]
    for t in range(n+1):
     for ss in combinations(cases,t):
      ok=True
      for loss in range(min(d,t)+1):
       for deleted in combinations(range(t),loss):
        kept=[v for i,v in enumerate(ss) if i not in deleted]
        if len(kept)<c or kept.count(key)<q or sum(w[x] for x in kept)<p:ok=False
      if ok:good.append(sum(3*x+y for x,y in ss))
    self.assertEqual(None if got is None else got[0],min(good,default=None))
 def test_worked(self):
  plan=(5,3,2,0,3,4,0);w={(0,3):1,(3,0):5}
  self.assertEqual(select(plan,3,w,{(3,0):1},2,5,0)[0],12)
  self.assertEqual(select(plan,3,w,{(3,0):1},2,5,1),(21,((3,0,2),(0,3,1))))
