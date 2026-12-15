from fractions import Fraction as F
from itertools import product
import unittest
from bellbounds import solve

def partitions(n):
    for a in range(n+1):
      for b in range(n-a+1):
       for c in range(n-a-b+1):
        yield a,b,c,n-a-b-c
# Independently enumerate joint contingency tables and action on each eigenaxis.
def oracle(x,z,bell):
    for c in partitions(4):
      if (c[1]+c[3],c[2]+c[3])!=(x,z):continue
      freq=[0]*4
      for b,j in product(range(4),repeat=2):freq[b^j]+=bell[b]*c[j]
      axial=[F(freq[0]+freq[k],16) for k in (1,2,3)]
      yield sum(axial)/3,min(axial)
class Tests(unittest.TestCase):
 def test_tables(self):
    for x,z in product(range(5),repeat=2):
     for b in partitions(4):
      r=solve(dict(flip_x=str(F(x,4)),flip_z=str(F(z,4)),bell=[str(F(i,4)) for i in b]))
      points=list(oracle(x,z,b))
      for key,i in [('average',0),('worst',1)]:
       self.assertEqual(F(r[key+'_min'][key]),min(y[i] for y in points))
       self.assertEqual(F(r[key+'_max'][key]),max(y[i] for y in points))
 def test_independence_not_guarantee(self):
    r=solve(dict(flip_x='1/4',flip_z='1/4',bell=[1,0,0,0]))
    self.assertEqual((r['average_min']['average'],r['average_max']['average'],r['independent']['average']),('2/3','5/6','17/24'))
    self.assertEqual((r['worst_min']['worst'],r['worst_max']['worst']),('1/2','3/4'))
    for key in ('average_min','average_max','worst_min','worst_max'):
      c=list(map(F,r[key]['distribution']))
      self.assertEqual((sum(c),c[1]+c[3],c[2]+c[3]),(1,F(1,4),F(1,4)))
 def test_invalid(self):
    with self.assertRaises(ValueError):solve(dict(flip_x='3/2',flip_z=0,bell=[1,0,0,0]))
