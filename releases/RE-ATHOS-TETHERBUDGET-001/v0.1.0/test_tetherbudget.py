from decimal import Decimal as D,localcontext
from fractions import Fraction as F
from random import Random
import unittest
from tetherbudget import evaluate,exponential,solve
class Tests(unittest.TestCase):
 def test_independent_decimal(self):
    rng=Random(1910)
    with localcontext() as c:
     c.prec=140
     for i in range(120):
      rows=[(rng.randrange(1,20),F(rng.randrange(1,9),500),rng.randrange(0,4),rng.randrange(0,50)) for j in range(3)]
      f=F(rng.randrange(1000,5001),1000); t=D(100);m=D(0)
      lo,hi,a,b=evaluate((100,rows),f,36)
      for l,k,g,j in rows:
       t+=j; sf=D(k.numerator*f.numerator)/D(k.denominator*f.denominator)
       b0=t*(D(l)*sf*g).exp()
       m+=(b0-t)/g if g else t*l*sf
       t=b0
      cv=lambda x:D(x.numerator)/D(x.denominator)
      self.assertTrue(cv(lo)-D('1e-120')<=t<=cv(hi)+D('1e-120'))
      self.assertTrue(cv(a)-D('1e-120')<=m<=cv(b)+D('1e-120'))
 def test_exact_zero_g_boundary(self):
    cfg=dict(anchor_n=100,segments=[[100,1000,1000000,0,0]],max_mass_kg=25,max_terminal_n=100)
    a=solve(cfg)
    self.assertEqual((a['largest_proven_factor_milli'],a['first_proven_excess']['factor_milli']),(2500,2501))
    self.assertIsNone(solve(dict(cfg,max_terminal_n=99))['largest_possible_factor_milli'])
 def test_invalid_and_enclosure(self):
    self.assertEqual(exponential(F(0),36),(1,1))
    with self.assertRaises(ValueError):
     solve(dict(anchor_n=1,segments=[[1,1,0,1,0]],max_mass_kg=1,max_terminal_n=1))
