from fractions import Fraction as F
from itertools import product
import unittest
from opening_frontier import frontier
class Exact(unittest.TestCase):
 def test_literal(self):
  count=0
  for n,k,seed in product(range(1,6),(2,3),range(9)):
   c=tuple((2*i+2+seed%3,9-2*i) for i in range(k))
   gate=[{(i,j): (i+2*j+t+seed)%5 for i,j in product(range(k),repeat=2) if (i+2*j+2*t+seed)%7!=0} for t in range(n)]
   literal={}
   for p in product(range(k),repeat=n):
    count+=1
    e=tuple(zip(p,p[1:]+p[:1]))
    if any(x not in g for x,g in zip(e,gate)):continue
    literal[p]=(sum(g[x] for x,g in zip(e,gate)),F(max(sum(c[i][w] for i in p) for w in (0,1)),n))
   pairs=set(literal.values())
   expected=sorted((f,v) for f,v in pairs if not any((g,u)!=(f,v) and g<=f and u<=v for g,u in pairs))
   got=frontier(c,gate)
   self.assertEqual([p[:2] for p in got],expected)
   for f,v,p in got:self.assertEqual(literal[p],(f,v))
  print(f"{count} literal sequences across 90 cases")
