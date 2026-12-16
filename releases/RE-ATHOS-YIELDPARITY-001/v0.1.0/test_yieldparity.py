from itertools import product,combinations
from fractions import Fraction as F
from math import comb
import unittest
from yieldparity import solve
class Verification(unittest.TestCase):
    def test_full_joint_probability_oracle(self):
        for n,k,p in ((n,k,p) for n in range(2,7) for k in range(1,n+1) for p in (F(0),F(1,3),F(1,2),F(1))):
            r=solve(dict(trials=n,target=k,marginal=str(p)))
            for key in ('lower','upper'):
                z=list(map(F,r[key]['count_weights']))
                P={b:z[sum(b)]/comb(n,sum(b)) for b in product((0,1),repeat=n)}
                self.assertEqual(sum(P.values()),1);self.assertGreaterEqual(min(P.values()),0)
                for j in range(n):
                    for ids in combinations(range(n),j):
                        self.assertEqual(sum(w for b,w in P.items() if all(b[i] for i in ids)),p**j)
                self.assertEqual(sum(w for b,w in P.items() if sum(b)>=k),F(r[key]['tail']))
    def test_even_odd_direct_count(self):
        self.assertEqual([solve(dict(trials=4,target=2,marginal='1/2'))[k]['tail'] for k in ('lower','upper')],['1/2','7/8'])
