from itertools import product
import unittest
from imperfect_verification import select
class Exact(unittest.TestCase):
 def test_literal(self):
  trials=0
  for seed,a,b in product(range(10),range(4),range(4)):
   M=tuple(tuple(None if (i+2*j+seed)%7==0 else (3*i+5*j+seed*i*j)%12 for j in range(3)) for i in range(4))
   R=((0,1,2),(1,2,3)); sub=(((0,1),(1,2)),((1,2),(2,3)))
   choices=[]
   for A,S,fee in zip(R,sub,(a,b)):
    found=[]
    for verify in (False,True):
     groups=S if verify else (A,)
     for js in product(range(3),repeat=len(groups)):
      bills=[M[i][j] for G,j in zip(groups,js) for i in G]
      if all(x is not None for x in bills):found.append((max(bills)+fee*verify,verify,js))
    choices.append(found)
   scores=[max(x[0] for x in policy) for policy in product(*choices)]
   got=select(M,R,sub,(a,b))
   self.assertEqual(None if got is None else got[0],min(scores,default=None))
   if got:
    for v,x in zip(choices,got[1]):self.assertIn(x,v)
   trials+=1
  print(trials,"complete literal policy cases")
