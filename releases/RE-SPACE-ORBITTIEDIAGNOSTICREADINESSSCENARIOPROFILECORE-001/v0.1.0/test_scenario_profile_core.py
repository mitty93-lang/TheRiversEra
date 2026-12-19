from fractions import Fraction as F
from itertools import product,combinations
import unittest
from cohort_schedule import schedule,at
from cohort_triage import groups
from scenario_profile_core import smallest_common_core
class Exact(unittest.TestCase):
 def test_literal_each_profile(self):
  for u,v,k,e,n in product(range(4),range(4),range(2),range(3),range(1,6)):
   z=schedule(u,v,k,0,e,F(1,4),4,n)
   if z is None:continue
   plan=z[1];cases=[at(plan,i) for i in range(n)]
   keys=sorted((a,b) for a,b,c in groups(plan))
   w={key:(key[0]+2*key[1])%5 for key in keys}
   profiles=((1,w,{},1,2),(3,{k:4-v for k,v in w.items()},{},2,1))
   s=[{keys[0]:1},{keys[-1]:2},{keys[0]:1,keys[-1]:1},{}]
   out,core=smallest_common_core(plan,profiles,s)
   def literal(idx):
    active=[s[i] for i in idx] or [{}]
    ans=[]
    for price,weight,quota,count,score in profiles:
     feasible=[]
     for j in range(n+1):
      for chosen in combinations(cases,j):
       surv=[tuple(max(0,chosen.count(key)-loss.get(key,0)) for key in keys) for loss in active]
       if all(sum(v)>=count and sum(weight[k]*x for k,x in zip(keys,v))>=score for v in surv):
        feasible.append(sum(price*a+b for a,b in chosen))
     ans.append(min(feasible,default=None))
    return tuple(ans)
   full=literal(range(len(s)))
   self.assertEqual(tuple(None if r is None else r[0] for r in out),full)
   self.assertEqual(literal(core),full)
   for size in range(len(core)):self.assertTrue(all(literal(z)!=full for z in combinations(range(len(s)),size)))
 def test_signal_changes_by_profile(self):
  p=(4,2,2,0,3,4,0);A=(3,0);B=(0,3)
  profiles=((3,{A:5,B:1},{},1,5),(3,{A:1,B:5},{},1,5))
  out,core=smallest_common_core(p,profiles,[{A:1},{B:1}])
  self.assertEqual((tuple(r[0] for r in out),core),((18,6),(0,1)))
