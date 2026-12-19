import itertools,unittest
from priced_action import choose
class Exact(unittest.TestCase):
 def test_literal(self):
  for k,s,e,B,c,d in itertools.product(range(2,6),(2,3,4),(1,2),range(6),(1,3),(1,2)):
   def value(a,b):
    increments=set()
    for x in range(k+3):
     for y in range(k+max(a,b)+3):
      for z in range(k+max(a,b)+3):
       increments.add(x*s)
       increments.add(x*s+e+y*s)
       if y>=a:increments.add(x*s+2*e+(y+z)*s)
       if y>=a and z>=b:
        for t in range(k):increments.add(x*s+3*e+(y+z+t)*s)
    return next(n for n in range(6,10*k+7) if all(10*k*((n+h)//k)>=9*(n+h) for h in increments))
   self.assertEqual(choose(k,s,e,6,B,c,d)[0],min(value(a,b) for a in range(B+1) for b in range(B+1) if a*c+b*d<=B))
 def test_example(self):
  self.assertEqual(choose(4,4,1,6,5,3,1),(16,))
