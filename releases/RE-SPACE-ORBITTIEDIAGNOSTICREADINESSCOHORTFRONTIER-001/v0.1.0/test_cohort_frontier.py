from fractions import Fraction as F
from itertools import product
import unittest
from cohort_frontier import solve
from cohort_regret import cohort
class Exact(unittest.TestCase):
 def test_literal_full_batches(self):
  for u,v,k,e,n in product(range(5),range(5),range(3),range(4),range(1,4)):
   lo,hi=F(1,3),F(3)
   plans=[(i,j) for i,j in product(range(u+1),range(v+1)) if max(0,i-k)+max(0,j-k)>e]
   out=solve(u,v,k,0,e,lo,hi,n)
   if not plans:
    self.assertIsNone(out);continue
   A=min(lo*i+j for i,j in plans);B=min(hi*i+j for i,j in plans)
   exact=min(max((lo*sum(x for x,y in batch)+sum(y for x,y in batch))/n-A,(hi*sum(x for x,y in batch)+sum(y for x,y in batch))/n-B) for batch in product(plans,repeat=n))
   self.assertEqual(out[0],exact)
   self.assertTrue(all(p in plans for p in out[3]))
 def test_better_than_rounded_pair(self):
  args=(3,3,1,0,1,F(1,4),F(4),4)
  self.assertEqual(solve(*args)[0],F(17,8))
  self.assertEqual(cohort(*args)[0],F(9,4))
