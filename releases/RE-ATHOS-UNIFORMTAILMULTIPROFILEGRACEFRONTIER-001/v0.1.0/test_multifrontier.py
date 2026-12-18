import unittest,itertools
from fractions import Fraction as F
from tree_oracle import labeled
from multifrontier import frontier
class Oracle(unittest.TestCase):
 def test_literal(self):
  w=("0000","1000","0100","0010","0001");count=0
  for wt,p,m,s,K in itertools.product(((8,1,1,1),(1,1,1,1)),((1,3),(3,1)),(1,2,3,4),(0,1,2),(1,2,3)):
   d=tuple(tuple((3*i*j+2*i+j+s)%9 for i in range(4)) for j in range(m))
   def vec(ts):
    obs={}
    for i,t in enumerate(ts):
     for word in w:
      r="".join(x for j,x in enumerate(word) if i!=j)
      obs.setdefault((r,t),set()).add(word)
    if max(map(len,obs.values()))>K:return None
    charges=[sum(p[int(x)] for x in t) for t in ts]
    v=tuple(sum(max(0,a-b) for a,b in zip(charges,target)) for target in d)
    return v,F(sum(a*b for a,b in zip(charges,wt)),sum(wt))
   valid=[x for ts in labeled(4) if (x:=vec(ts)) is not None]
   score=frontier(w,wt,p,d,K)
   if not valid:self.assertIsNone(score)
   else:
    floors=tuple(min(v[i] for v,c in valid) for i in range(m))
    self.assertEqual(score['floors'],floors)
    pairs={(max(v),max(x-y for x,y in zip(v,floors)),c) for v,c in valid}
    out=sorted(p for p in pairs if not any(q!=p and all(a<=b for a,b in zip(q,p)) for q in pairs))
    self.assertEqual([x[:3] for x in score['frontier']],out)
    for _,_,c,(v,t) in score['frontier']:self.assertEqual(vec(t),(v,c))
   count+=1
  print(f"{count} profiles with {len(labeled(4))} labeled trees each")
