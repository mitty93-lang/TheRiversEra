from fractions import Fraction as F
from itertools import product
import unittest
from ambiguous_signals import frontier
class Exact(unittest.TestCase):
 def test_oracle(self):
  count=0
  for n,seed in product(range(1,4),range(8)):
   menus=[]
   for w in range(3):
    c=tuple(1+(i*3+2*w+seed)%8 for i in range(3))
    g=[{(i,j):0 if i==j else 1<<((i+j+t+w)%2) for i,j in product(range(3),repeat=2) if (i+2*j+t+w+seed)%6!=0} for t in range(n)]
    menus.append((c,g))
   for groups in (((0,1,2),),((0,1),(1,2)),((0,2),(0,1,2))):
    pairs=set()
    for mask in range(4):
     vals=[]
     for group in groups:
      scores=[]
      for seq in product(range(3),repeat=n):
       count+=1
       e=tuple(zip(seq,seq[1:]+seq[:1]))
       if all(all(x in gate and not(gate[x]&~mask) for x,gate in zip(e,menus[i][1])) for i in group):
        scores.append(F(max(sum(menus[i][0][j] for j in seq) for i in group),n))
      if scores:vals.append(min(scores))
     if len(vals)==len(groups):pairs.add((2*(mask&1)+3*((mask>>1)&1),max(vals)))
    expected=tuple(sorted(x for x in pairs if not any(y!=x and y[0]<=x[0] and y[1]<=x[1] for y in pairs)))
    self.assertEqual(frontier(menus,(2,3),groups),expected)
  print(count,"literal sequences under permit selections; 72 cases")
