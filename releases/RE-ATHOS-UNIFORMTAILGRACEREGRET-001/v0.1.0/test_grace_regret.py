import unittest,itertools
from fractions import Fraction as F
from grace_regret import frontier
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
   choices=[(v,ts) for ts in labeled(4) if (v:=val(ts)) is not None]
   got=frontier(words,w,p,(d1,d2),k)
   if not choices:
    self.assertIsNone(got)
   else:
    base=tuple(min(v[2+i] for v,_ in choices) for i in range(2))
    def reg(v):return max(v[2]-base[0],v[3]-base[1])
    self.assertEqual(got['floors'],base)
    self.assertEqual(got['minimax_grace']['cap'],min(v[0] for v,_ in choices))
    self.assertEqual(got['minimax_regret']['regret'],min(reg(v) for v,_ in choices))
    for key in ('minimax_grace','minimax_regret'):
     a=got[key];v=val(a['tags'])
     self.assertEqual((a['cap'],a['expected'],a['grace'],a['regret']),(v[0],str(v[1]),v[2:],reg(v)))
   total+=1
  print(total,len(labeled(4)), "literal profile/tree checks")
