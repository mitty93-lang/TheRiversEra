from fractions import Fraction as F
from itertools import product
import unittest
from maintenance_windows import solve
class Exact(unittest.TestCase):
 def test_literal(self):
  count=0
  for n,k,seed in product(range(1,6),(2,3),range(9)):
   c=tuple((i*2+1,8-i*2) for i in range(k))
   f=tuple(tuple(0 if i==j else (i+2*j+seed)%4 for j in range(k)) for i in range(k))
   gates=[{(i,j) for i,j in product(range(k),repeat=2) if (i+2*j+2*t+seed)%5 not in (0,1)} for t in range(n)]
   opts=[]
   for p in product(range(k),repeat=n):
    count+=1
    edges=tuple(zip(p,p[1:]+p[:1]))
    if any(e not in g for e,g in zip(edges,gates)):continue
    fee=sum(f[i][j] for i,j in edges)
    opts.append((F(fee+max(sum(c[i][world] for i in p) for world in (0,1)),n),fee))
   got=solve(c,f,gates)
   self.assertEqual(None if got is None else got[:2],min(opts,default=None))
   if got:self.assertTrue(all(e in g for e,g in zip(zip(got[2],got[2][1:]+got[2][:1]),gates)))
  print(f"{count} literal sequences across 90 cases")
