import itertools,unittest
from cost_corners import minimum_cost
from report_cost import minimum_cost as linear
class Exact(unittest.TestCase):
 def test_reference_scan(self):
  for u,v,c,d,a,b,e in itertools.product(range(9),range(9),(1,2,4),(1,3,4),range(3),range(3),range(4)):
   self.assertEqual(minimum_cost(u,v,c,d,a,b,e),linear(u,v,c,d,a,b,e))
 def test_large_counts(self):
  m=10**12
  n=3*m+1
  self.assertEqual(minimum_cost(n,n,4,1,m,m,m),(n,n,0,n))
  self.assertEqual(minimum_cost(3*m,3*m,4,1,m,m,m),(11*m+4,5*m+1,2*m+1,3*m))
  self.assertIsNone(minimum_cost(2*m,2*m,4,1,m,m,m))
