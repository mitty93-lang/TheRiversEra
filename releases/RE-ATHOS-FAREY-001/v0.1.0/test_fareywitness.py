from fractions import Fraction as F
from math import gcd
import unittest
from fareywitness import analyze, farey

class FareyTests(unittest.TestCase):
    def test_complete_and_neighbor_determinants(self):
        for n in range(1, 53):
            expected = sorted({F(p,q) for q in range(1,n+1) for p in range(q+1)})
            pairs = list(farey(n))
            self.assertEqual([F(*x) for x in pairs], expected)
            self.assertEqual(len(pairs), 1+sum(gcd(p,q)==1 for q in range(1,n+1) for p in range(1,q+1)))
            self.assertTrue(all(c*b-a*d == 1 and b+d > n for (a,b),(c,d) in zip(pairs,pairs[1:])))
    def test_intervals_against_enumeration(self):
        bounds = list(map(F,['0','1/17','1/4','1/2','2/3','8/9','1']))
        for n in range(1,31):
            all_ratios = sorted({F(p,q) for q in range(1,n+1) for p in range(q+1)})
            for i, lo in enumerate(bounds):
                for hi in bounds[i:]:
                    inside = [v for v in all_ratios if lo <= v <= hi]
                    before = [v for v in all_ratios if v < lo]
                    after = [v for v in all_ratios if v > hi]
                    r = analyze(dict(order=n, lower=str(lo), upper=str(hi)))
                    self.assertEqual((r['count'], r['first'], r['last'], r['predecessor'], r['successor']),
                                     (len(inside), str(inside[0]) if inside else None,
                                      str(inside[-1]) if inside else None,
                                      str(before[-1]) if before else None, str(after[0]) if after else None))
    def test_invalid(self):
        for n, lo, hi in [(0,'0','1'),(True,'0','1'),(5,'1/0','1'),(5,'3/4','1/4'),(5,'0','2')]:
            with self.assertRaises(ValueError):
                analyze(dict(order=n, lower=lo, upper=hi))
