import unittest
from fractions import Fraction as F
from itertools import product
from tree_oracle import labeled
from stratified_mass import stratified
def vertices(bounds,mass):
 for j,(lo,hi) in enumerate(bounds):
  others=[q for i,q in enumerate(bounds) if i!=j]
  for values in product(*others):
   p=mass-sum(values)
   if lo<=p<=hi:yield values[:j]+(p,)+values[j:]
class Exact(unittest.TestCase):
 def test_literal(self):
  w=("0000","1000","0100","0010","0001");cases=0
  for p,seed,k,b in product(((1,3),(3,1)),range(4),(1,2,3),(0,2,4,7)):
   weights=(8,1,1,1)
   d=tuple(tuple((3*i*j+2*i+j+seed)%9 for i in range(4)) for j in range(4))
   bounds=((F(0),F(1,2)),(F(0),F(1,2)),(F(1,8),F(3,4)),(F(1,8),F(3,4))) if seed%2 else ((F(0),F(1)),)*4
   groups=(((0,1),F(1,2)),((2,3),F(1,2)))
   verts=[a+b for a,b in product(vertices(bounds[:2],F(1,2)),vertices(bounds[2:],F(1,2)))]
   def literal(ts):
    obs={}
    for i,t in enumerate(ts):
     for word in w:
      r="".join(x for j,x in enumerate(word) if i!=j)
      obs.setdefault((r,t),set()).add(word)
    if max(map(len,obs.values()))>k:return None
    c=[sum(p[int(x)] for x in t) for t in ts]
    v=tuple(sum(max(0,a-z) for a,z in zip(c,target)) for target in d)
    inside=tuple(i for i,g in enumerate(v) if g<=b)
    return min(sum(a[i] for i in inside) for a in verts), F(sum(a*z for a,z in zip(c,weights)),sum(weights)),(v,ts,inside)
   points={x[:2] for ts in labeled(4) if (x:=literal(ts)) is not None}
   exact=sorted((x for x in points if not any(y!=x and y[0]>=x[0] and y[1]<=x[1] for y in points)),key=lambda x:(-x[0],x[1]))
   got=stratified(w,weights,p,d,k,b,bounds,groups)
   self.assertEqual([x[:2] for x in got],exact)
   for x in got:self.assertEqual(x,literal(x[2][1]))
   cases+=1
  print(cases,len(labeled(4)),"profiles and trees per profile; box-simplex vertices checked independently")
