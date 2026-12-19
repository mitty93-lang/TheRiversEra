from fractions import Fraction as F
from itertools import product,combinations
import unittest
from cohort_schedule import schedule,at
from cohort_triage import groups
from scenario_reduction import reduce_losses,solve
class Exact(unittest.TestCase):
 def test_all_profiles(self):
  for u,v,k,e,n in product(range(4),range(4),range(2),range(3),range(1,6)):
   z=schedule(u,v,k,0,e,F(1,4),4,n)
   if z is None:continue
   p=z[1];cases=[at(p,i) for i in range(n)]
   caps={(a,b):c for a,b,c in groups(p)};keys=sorted(caps)
   s=[{}, {keys[0]:1},{keys[0]:3},{keys[-1]:2},{keys[0]:3}]
   w={x:(x[0]+2*x[1])%4 for x in keys}
   for size,score in product(range(3),range(4)):
    out,reduced,cover=solve(p,3,w,{},size,score,s)
    for original,i in zip(s,cover):
     self.assertTrue(all(reduced[i][key]>=min(caps[key],original.get(key,0)) for key in keys))
    options=[]
    for j in range(n+1):
     for subset in combinations(cases,j):
      pairs=[(sum(max(0,subset.count(x)-v.get(x,0)) for x in keys),sum(w[x]*max(0,subset.count(x)-v.get(x,0)) for x in keys)) for v in s]
      if all(c>=size and a>=score for c,a in pairs):options.append(sum(3*x+y for x,y in subset))
    self.assertEqual(None if out is None else out[0],min(options,default=None))
 def test_incomparable_kept(self):
  R,C=reduce_losses({"A":2,"B":2},[{},{"A":1},{"A":9},{"B":2},{"A":2}])
  self.assertEqual(len(R),2)
  self.assertEqual(C[2],C[4])
  self.assertNotEqual(C[2],C[3])
