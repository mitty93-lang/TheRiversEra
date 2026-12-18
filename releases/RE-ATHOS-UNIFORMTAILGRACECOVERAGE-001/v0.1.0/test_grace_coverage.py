import unittest,itertools
from fractions import Fraction as F
from tree_oracle import labeled
from grace_coverage import coverage
class Oracle(unittest.TestCase):
 def test_literal(self):
  w=("0000","1000","0100","0010","0001");count=0
  for wt,p,s,K,b in itertools.product(((8,1,1,1),(1,1,1,1)),((1,3),(3,1)),range(4),(1,2,3),(0,2,4,7)):
   d=tuple(tuple((3*i*j+2*i+j+s)%9 for i in range(4)) for j in range(4))
   def vec(ts):
    obs={}
    for i,t in enumerate(ts):
     for word in w:
      r="".join(x for j,x in enumerate(word) if i!=j)
      obs.setdefault((r,t),set()).add(word)
    if max(map(len,obs.values()))>K:return None
    charges=[sum(p[int(x)] for x in t) for t in ts]
    v=tuple(sum(max(0,a-z) for a,z in zip(charges,target)) for target in d)
    inside=tuple(i for i,g in enumerate(v) if g<=b)
    return len(inside),F(sum(a*z for a,z in zip(charges,wt)),sum(wt)),(v,ts,inside)
   pairs={x[:2] for ts in labeled(4) if (x:=vec(ts)) is not None}
   exact=sorted((x for x in pairs if not any(y!=x and y[0]>=x[0] and y[1]<=x[1] for y in pairs)),key=lambda t:(-t[0],t[1]))
   found=coverage(w,wt,p,d,K,b)
   self.assertEqual([x[:2] for x in found],exact)
   for v in found:self.assertEqual(v,vec(v[2][1]))
   count+=1
  print(f"{count} profiles with {len(labeled(4))} labeled trees each")
