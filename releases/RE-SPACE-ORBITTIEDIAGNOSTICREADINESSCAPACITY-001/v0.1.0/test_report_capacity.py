import itertools,unittest
from orientation import minimum_erasures_for_collision
from report_capacity import minimum_questions
class Exact(unittest.TestCase):
 def test_all_plans(self):
  for u,v,a,b,e in itertools.product(range(7),range(7),range(3),range(3),range(4)):
   feasible=[]
   for i,j in itertools.product(range(u+1),range(v+1)):
    if minimum_erasures_for_collision((0,)*i+(1,)*j,(1,)*i+(0,)*j,a,b)>e:
     feasible.append((i+j,i,j))
   got=minimum_questions(u,v,a,b,e)
   if feasible:
    self.assertIn(got,feasible)
    self.assertEqual(got[0],min(feasible)[0])
   else:self.assertIsNone(got)
 def test_worked(self):
  self.assertEqual(minimum_questions(4,4,2,0,1),(4,4,0))
  self.assertEqual(minimum_questions(3,3,2,0,1),(6,3,3))
  self.assertIsNone(minimum_questions(3,2,2,0,1))
