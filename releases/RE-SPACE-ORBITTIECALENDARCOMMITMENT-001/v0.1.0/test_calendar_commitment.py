from fractions import Fraction as F
from itertools import product
import unittest
from calendar_commitment import compare
class Exact(unittest.TestCase):
 def test_literal(self):
  count=0
  for n,k,seed in product(range(1,5),(2,3),range(7)):
   price=(2,3)
   menus=[]
   for w in range(2):
    c=tuple(1+(i*3+2*w+seed)%8 for i in range(k))
    windows=[{(i,j):0 if i==j else 1<<((i+j+t+w)%2) for i,j in product(range(k),repeat=2)
              if (i+2*j+t+w+seed)%6!=0} for t in range(n)]
    menus.append((c,windows))
   A=set();B=set()
   for mask in range(4):
    valid=[{},{}]
    for seq in product(range(k),repeat=n):
     count+=1
     e=tuple(zip(seq,seq[1:]+seq[:1]))
     for i,(c,g) in enumerate(menus):
      if all(x in gate and not(gate[x]&~mask) for x,gate in zip(e,g)):
       valid[i][seq]=F(sum(c[j] for j in seq),n)
    fee=sum(x for i,x in enumerate(price) if mask>>i&1)
    common=set(valid[0])&set(valid[1])
    if common:A.add((fee,min(max(v[p] for v in valid) for p in common)))
    if all(valid):B.add((fee,max(min(v.values()) for v in valid)))
   def prune(s):return tuple(sorted(x for x in s if not any(y!=x and y[0]<=x[0] and y[1]<=x[1] for y in s)))
   self.assertEqual(compare(menus,price),(prune(A),prune(B)))
  print(f"{count} literal sequences under prechosen permit sets; 56 fixtures")
