from itertools import product,combinations
from fractions import Fraction as F
import unittest
from mixed_price_regret import choose
from price_regret import least_regret
class Exact(unittest.TestCase):
 def test_independent_full_plan_hull(self):
  for u,v,k,e,hi in product(range(7),range(7),range(3),range(5),(F(2),)):
   lo=F(1,2)
   p=[(i,j) for i,j in product(range(u+1),range(v+1)) if max(0,i-k)+max(0,j-k)>e]
   got=choose(u,v,k,0,e,lo,hi)
   if not p:
    self.assertIsNone(got);continue
   A=min(lo*i+j for i,j in p);B=min(hi*i+j for i,j in p)
   target=(B-A)/(hi-lo)
   frontier=[(F(i),F(j)) for i,j in p]
   for (i,j),(r,s) in combinations(p,2):
    if min(i,r)<target<max(i,r):
     frontier.append((target,F(j)+(target-i)*(s-j)/(r-i)))
   self.assertEqual(got[0],min(max(lo*i+j-A,hi*i+j-B) for i,j in frontier))
 def test_exact_witness(self):
  self.assertEqual(least_regret(3,3,1,0,1,F(1,2),2)[0],F(3,2))
  self.assertEqual(choose(3,3,1,0,1,F(1,2),2),(F(1),(0,3),(3,0),F(2,3)))
