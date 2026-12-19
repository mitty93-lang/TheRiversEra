from fractions import Fraction as F
from itertools import product
import unittest
from cohort_schedule import schedule
from cohort_triage import groups
from scenario_profile_core import smallest_common_core
from scenario_blockers import core_with_blockers
class Exact(unittest.TestCase):
 def test_optimizer_against_repeated_solves(self):
  for u,v,k,e,n in product(range(4),range(4),range(2),range(3),range(1,6)):
   z=schedule(u,v,k,0,e,F(1,4),4,n)
   if z is None:continue
   plan=z[1];keys=sorted((a,b) for a,b,c in groups(plan))
   w={key:(key[0]+2*key[1])%5 for key in keys}
   p=((1,w,{},1,2),(3,{k:4-v for k,v in w.items()},{keys[-1]:1},2,1))
   s=[{keys[0]:1},{keys[-1]:2},{keys[0]:1,keys[-1]:1},{}]
   out,ids,blocks=core_with_blockers(plan,p,s)
   self.assertEqual((out,ids),smallest_common_core(plan,p,s))
   self.assertTrue(all(set(b)&set(ids) for b in blocks))
   self.assertFalse(any(set(a)<set(b) for a in blocks for b in blocks))
 def test_two_necessary_losses(self):
  plan=(4,2,2,0,3,4,0);A=(3,0);B=(0,3)
  p=((3,{A:5,B:1},{},1,5),(3,{A:1,B:5},{},1,5))
  _,ids,b=core_with_blockers(plan,p,[{A:1},{B:1}])
  self.assertEqual((ids,b),((0,1),((0,),(1,))))
