import unittest,itertools
from fractions import Fraction as F
from robust_grace import frontier
from tree_oracle import labeled
class Verify(unittest.TestCase):
 def test_literal(self):
  words=("0000","1000","0100","0010","0001")
  total=0
  for w,p,d1,d2,k in itertools.product(((8,1,1,1),(1,1,1,1)),((1,3),(3,1)),((6,3,4,8),(3,2,6,6)),((9,9,9,9),(4,8,3,3)),(1,2,3)):
   def val(tags):
    seen={}
    for i,t in enumerate(tags):
     for b in words:
      receipt="".join(x for j,x in enumerate(b) if i!=j)
      seen.setdefault((receipt,t),set()).add(b)
    if max(map(len,seen.values()))>k:return None
    costs=[sum(p[int(j)] for j in x) for x in tags]
    g,h=(sum(max(0,c-v) for c,v in zip(costs,d)) for d in (d1,d2))
    return max(g,h),F(sum(a*b for a,b in zip(costs,w)),sum(w)),g,h
   pairs={(x,y) for ts in labeled(4) if (v:=val(ts)) is not None for x,y,_,_ in [v]}
   expect=sorted((g,c) for g,c in pairs if not any((a,b)!=(g,c) and a<=g and b<=c for a,b in pairs))
   got=frontier(words,w,p,(d1,d2),k)
   self.assertEqual([(g,c) for g,c,_ in got],expect)
   for g,c,(a,b,tags) in got:self.assertEqual(val(tags),(g,c,a,b))
   total+=1
  print(total,len(labeled(4)), "literal profiles and trees per profile")
