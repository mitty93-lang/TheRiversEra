import unittest,itertools
from frontload import earliest
class Check(unittest.TestCase):
 def test_witness(self):
  self.assertEqual((earliest(3,3,1,(2,0),6),earliest(3,3,1,(1,1),6)),(12,15))
 def test_membership(self):
  for s,e,a,b,j,d in itertools.product(range(1,6),range(1,4),range(7),range(7),range(4),range(151)):
   def legal(v):
    return any(d-r*s-j*e>=v*s and (d-r*s-j*e)%s==0 for r in range(d//s+1))
   self.assertTrue(not legal(a+b if j>=2 else 0) or legal((a if j==2 else a+b) if j>=2 else 0))
