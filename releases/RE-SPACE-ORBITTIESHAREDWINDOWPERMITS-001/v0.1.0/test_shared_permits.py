from fractions import Fraction as F
from itertools import product
import unittest
from shared_permits import frontier
class Oracle(unittest.TestCase):
 def test_literal(self):
  count=0
  for n,k,seed in product(range(1,5),(2,3),range(8)):
   price=(1+seed%2,2,3)
   menus=[]
   for w in range(2):
    costs=tuple(1+(i+2*w+seed)%7 for i in range(k))
    windows=[{(i,j):0 if i==j else 1<<((i+j+t+w)%3) for i,j in product(range(k),repeat=2) if (i+2*j+t+w+seed)%7!=0} for t in range(n)]
    menus.append((costs,windows))
   out=set()
   for mask in range(8):
    maxima=[]
    for costs,gates in menus:
     scores=[]
     for p in product(range(k),repeat=n):
      count+=1
      if all((x in g and not(g[x]&~mask)) for x,g in zip(zip(p,p[1:]+p[:1]),gates)):
       scores.append(F(sum(costs[i] for i in p),n))
     if scores:maxima.append(min(scores))
    if len(maxima)==2:out.add((sum(x for i,x in enumerate(price) if mask>>i&1),max(maxima)))
   expected=sorted((a,b) for a,b in out if not any((u,v)!=(a,b) and u<=a and v<=b for u,v in out))
   self.assertEqual(frontier(menus,price),tuple(expected))
  print(f"{count} literal evaluated sequences under preselected permits; 64 fixtures")
