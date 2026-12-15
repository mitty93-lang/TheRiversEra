from fractions import Fraction as F
from itertools import product
from random import Random
import unittest
from samplerisk import solve

def tail(n,k,p):
    row=[F(1)]+[F(0)]*k
    for i in range(n):row=[row[j]*(1-p)+(row[j-1]*p if j else 0) for j in range(k+1)]
    return sum(row)
class Tests(unittest.TestCase):
 def test_exhaustive(self):
    rng=Random(2010)
    for i in range(80):
      g=[(F(rng.randrange(2,9),10),rng.randrange(3),rng.randrange(4,9)) for j in range(3)]
      conf=F(rng.randrange(4,10),10)
      expected=min(((sum(ns),sum(tail(n,k,p) for n,(p,k,m) in zip(ns,g)),ns)
          for ns in product(*[range(k+1,m+1) for p,k,m in g])
          if sum(tail(n,k,p) for n,(p,k,m) in zip(ns,g))<=1-conf),default=None)
      r=solve(dict(confidence=str(conf),groups=[[str(p),k,m] for p,k,m in g]))
      self.assertEqual(r['feasible'],expected is not None)
      if expected:
       v=r['plan'];self.assertEqual((v['total_samples'],F(v['sum_null_tails']),tuple(v['allocation'])),expected)
 def test_closed_form(self):
    r=solve(dict(confidence='15/16',groups=[['1/2',0,8]]))
    self.assertEqual(r['plan']['allocation'],[4])
    self.assertEqual(r['preceding']['sum_null_tails'],'1/8')
 def test_invalid(self):
    with self.assertRaises(ValueError):solve(dict(confidence='19/20',groups=[['1/10',5,5]]))
