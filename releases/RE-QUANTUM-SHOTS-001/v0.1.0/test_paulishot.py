from fractions import Fraction as F
from itertools import product
from math import comb
import unittest
from paulishot import interval,solve

class ShotTests(unittest.TestCase):
 def test_analytic(self):
    self.assertEqual(interval(3,3,F(1,8)),(F(1,2),F(1)))
    self.assertEqual(interval(0,3,F(1,8)),(F(0),F(1,2)))
 def test_independent_joint_coverage(self):
    r=F(1,120); forbidden=F(1,20)
    for n in (2,3,5,8):
     boxes=[interval(k,n,r) for k in range(n+1)]
     for p in ((F(1,4),F(1,4),F(1,4),F(1,4)),(F(1,2),F(1,2),0,0),
               (F(7,10),F(1,10),F(1,10),F(1,10)),(F(1),F(0),F(0),F(0))):
      probabilities=[p[0]+p[i] for i in range(1,4)]
      good=[[lo<=t<=hi for lo,hi in boxes] for t in probabilities]
      masses=[[comb(n,k)*t**k*(1-t)**(n-k) for k in range(n+1)] for t in probabilities]
      coverage=sum(masses[0][i]*masses[1][j]*masses[2][k] for i,j,k in product(range(n+1),repeat=3)
                   if good[0][i] and good[1][j] and good[2][k])
      self.assertGreaterEqual(coverage,1-forbidden)
 def test_data_contract(self):
    empty=solve(dict(confidence='19/20',shots={}))
    self.assertEqual(empty['channel']['average_fidelity'],['1/3','1'])
    self.assertFalse(solve(dict(confidence='19/20',shots={a:[0,120] for a in 'XYZ'}))['channel']['feasible'])
    with self.assertRaises(ValueError):solve(dict(confidence='19/20',shots={'X':[5,4]}))
