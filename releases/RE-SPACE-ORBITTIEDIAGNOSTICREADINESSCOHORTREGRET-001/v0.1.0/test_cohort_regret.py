from itertools import product
from fractions import Fraction as F
import unittest
from cohort_regret import cohort
from mixed_price_regret import choose
from price_breaks import support,value
class Exact(unittest.TestCase):
 def test_every_batch_split(self):
  for u,v,k,e,N,high in product(range(6),range(6),range(3),range(4),range(1,10),(F(2),F(3))):
   low=F(1,2)
   out=cohort(u,v,k,0,e,low,high,N)
   z=choose(u,v,k,0,e,low,high)
   if z is None:
    self.assertIsNone(out);continue
   _,p,q,w=z
   s=support(u,v,k,0,e);A=value(s,low);B=value(s,high)
   literal=[]
   for i in range(N+1):
    worlds=[p]*i+[q]*(N-i)
    literal.append(max(sum(r*x+y for x,y in worlds)/N-base for r,base in ((low,A),(high,B))))
   self.assertEqual(out[0],min(literal))
 def test_fractional_tie(self):
  self.assertEqual([cohort(3,3,1,0,1,F(1,2),2,n)[0] for n in (1,2,3,4,5,6)],[F(3,2),F(3,2),F(1),F(9,8),F(6,5),F(1)])
