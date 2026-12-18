import unittest
from itertools import product
from verification import select
class Exact(unittest.TestCase):
 def test_literal(self):
  checked=0
  for seed in range(14):
   c=tuple(tuple(None if (i+2*j+seed)%7==0 else (2*i+3*j+seed*i*j)%13 for j in range(4)) for i in range(3))
   R=((0,1),(1,2))
   for fees in product(range(5),repeat=2):
    options=[]
    for rr,f in zip(R,fees):
     values=[]
     for audit in (0,1):
      for p in product(range(4),repeat=2):
       if not audit and p[0]!=p[1]:continue
       col=[c[i][j] for i,j in zip(rr,p)]
       if all(v is not None for v in col):values.append(max(col)+audit*f)
     options.append(values)
    want=min((max(x) for x in product(*options)),default=None)
    got=select(c,R,fees)
    self.assertEqual(None if got is None else got[0],want)
    checked+=1
  print(checked,"independent full-policy cases")
