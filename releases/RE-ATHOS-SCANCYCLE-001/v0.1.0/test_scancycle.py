from fractions import Fraction as F
from itertools import permutations
from random import Random
import unittest
from scancycle import report

def oracle(order,mode):
    average=F(0)
    for j,(name,p,d,q,r) in enumerate(order):
        # Markov first-step equations: one required dwell path, followed
        # by another visit after failure with additive recovery delay.
        first=sum(o[2] for o in order[:j+1])
        repeat=sum(o[2] for o in order[j+1:]+order[:j+1]) if mode=='continue' else first
        rest=repeat+r
        at_first_try=(1-q)*rest/q
        average+=p*(first+at_first_try)
    return average
class Tests(unittest.TestCase):
 def test_permutation_oracle(self):
    rng=Random(1810)
    for n in range(2,6):
     for _ in range(20):
      w=[rng.randint(1,9) for j in range(n)]
      a=[(str(j),F(w[j],sum(w)),F(rng.randint(1,10)),F(rng.randint(1,4),4),F(rng.randint(0,5))) for j in range(n)]
      for mode in ('continue','restart'):
       actual=report(dict(retry=mode,options=[[o[0],*map(str,o[1:])] for o in a]))
       self.assertEqual(F(actual['optimal']['expected_ms']),min(oracle(list(p),mode) for p in permutations(a)))
 def test_baves(self):
    a=[['A','3/5',10,1,0],['B','2/5',1,1,0]]
    r=report(dict(retry='continue',options=a))
    self.assertEqual((r['optimal']['order'],r['optimal']['expected_ms'],r['frequency_only']['expected_ms']),(['B','A'],'7','52/5'))
    a=[['A','3/5',1,1,0],['B','2/5',1,'1/2',5]]
    self.assertEqual(report(dict(retry='continue',options=a))['optimal']['order'],['A','B'])
    self.assertEqual(report(dict(retry='restart',options=a))['optimal']['order'],['B','A'])
 def test_unreachable(self):
    self.assertFalse(report(dict(retry='continue',options=[['A',1,5,0,0]]))['feasible'])
    with self.assertRaises(ValueError):report(dict(retry='restart',options=[['A',1,0,1,0]]))
