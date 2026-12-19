import itertools,unittest
from orientation import minimum_erasures_for_collision
from report_cost import minimum_cost
class Exact(unittest.TestCase):
 def test_full_enumeration(self):
  for u,v,c,d,a,b,e in itertools.product(range(6),range(6),(1,4),(1,3),range(3),range(2),range(3)):
   expected=min(((c*i+d*j,i+j,i,j) for i,j in itertools.product(range(u+1),range(v+1)) if minimum_erasures_for_collision((0,)*i+(1,)*j,(1,)*i+(0,)*j,a,b)>e),default=None)
   self.assertEqual(minimum_cost(u,v,c,d,a,b,e),expected)
 def test_worked(self):
  self.assertEqual(minimum_cost(4,3,4,1,2,0,1),(15,6,3,3))
  self.assertEqual(minimum_cost(4,3,1,1,2,0,1),(4,4,4,0))
  self.assertIsNone(minimum_cost(3,2,4,1,2,0,1))
