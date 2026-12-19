from fractions import Fraction as F
import itertools,unittest
from cohort_schedule import schedule,at
from cohort_linear import solve
class Exact(unittest.TestCase):
 def test_aggregate_prefix_and_each_certificate(self):
  for u,v,k,e,N in itertools.product(range(6),range(6),range(3),range(4),range(1,7)):
   args=(u,v,k,0,e,F(1,4),F(4),N)
   z=schedule(*args);previous=solve(*args)
   if previous is None:self.assertIsNone(z);continue
   regret,x,y,p,q,m=previous
   self.assertEqual(z[0],regret)
   words=[at(z[1],i) for i in range(N)]
   self.assertEqual((sum(a for a,b in words),sum(b for a,b in words)),(x,y))
   self.assertTrue(all(a<=u and b<=v and max(0,a-k)+max(0,b-k)>e for a,b in words))
   P=Q=M=X=0
   for i,(a,b) in enumerate(words,1):
    if b==0:P+=1
    elif a==0:Q+=1
    else:M+=1;X+=a
    self.assertLess(abs(F(P)-F(i*p,N)),1)
    self.assertLess(abs(F(Q)-F(i*q,N)),2)
    self.assertLess(abs(F(M)-F(i*m,N)),2)
    if m:self.assertLess(abs(F(X)-F(M*(x-p*(k+e+1)),m)),1)
 def test_random_access(self):
  v=schedule(3,3,1,0,1,F(1,4),F(4),10000)
  self.assertEqual(v[0],F(9,5))
  self.assertEqual(sum(at(v[1],9999)),3)
  with self.assertRaises(IndexError):at(v[1],10000)
