import itertools,unittest
from orientation import minimum_erasures_for_collision
class Exact(unittest.TestCase):
 def test_literal(self):
  for n in range(6):
   for plus in range(n+1):
    for minus in range(n-plus+1):
     x=(0,)*plus+(1,)*minus+(0,)*(n-plus-minus)
     y=(1,)*plus+(0,)*minus+(0,)*(n-plus-minus)
     for a,b in itertools.product(range(3),repeat=2):
      def compatible(w,z):
       return sum(u==0 and v==1 for u,v in zip(w,z))<=a and sum(u==1 and v==0 for u,v in zip(w,z))<=b
      exact=min(z.count(None) for z in itertools.product((0,1,None),repeat=n) if compatible(x,z) and compatible(y,z))
      self.assertEqual(minimum_erasures_for_collision(x,y,a,b),exact)
 def test_witness(self):
  self.assertEqual(minimum_erasures_for_collision((0,0,0,0),(1,1,1,1),2,0),2)
  self.assertEqual(minimum_erasures_for_collision((0,0,1,1),(1,1,0,0),2,0),0)
