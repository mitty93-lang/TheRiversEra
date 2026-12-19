from fractions import Fraction as F
from itertools import product,combinations
import unittest
from cohort_schedule import schedule,at
from cohort_triage import groups,triage
from priority_triage import guaranteed
class Exact(unittest.TestCase):
 def test_all_literal_subsets(self):
  lo,hi=F(1,4),F(4)
  for u,v,k,e,n in product(range(5),range(5),range(3),range(3),range(1,6)):
   z=schedule(u,v,k,0,e,lo,hi,n)
   if not z:continue
   plan=z[1];cases=[at(plan,i) for i in range(n)]
   for B,t in product((0,3,6,F(15,2),12,35),(0,1)):
    weights={(a,b):(1+((a+2*b)%5) if t else ((a+b)%4)) for a,b,c in groups(plan)}
    out=guaranteed(plan,B,lo,hi,weights)
    feasible=[]
    for i in range(n+1):
     for subset in combinations(cases,i):
      spend=sum(hi*a+b for a,b in subset)
      if spend<=B:feasible.append((-sum(weights[a,b] for a,b in subset),spend))
    score,spend=min(feasible)
    self.assertEqual(out[:2],(-score,spend))
 def test_priority_reversal(self):
  plan=(5,3,2,0,3,4,0); weights={(3,0):5,(0,3):1}
  self.assertEqual(sum(x[2] for x in triage(plan,9,1,3)[0]),2)
  self.assertEqual(guaranteed(plan,9,1,3,weights),(5,9,((3,0,1),)))
