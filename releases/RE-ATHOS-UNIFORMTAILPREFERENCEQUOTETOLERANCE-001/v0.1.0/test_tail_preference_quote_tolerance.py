"""Independent subset enumeration at the selected and full envelope intersections."""
import unittest
from fractions import Fraction as F
from itertools import combinations,product
from tail_preference_quote_tolerance import tolerance_frontier,fixture

def upper_envelope_gap(full,selected,l,h):
    points={F(l),F(h)}
    for lines in (full,selected):
        for (a,b),(c,d) in combinations(lines,2):
            if b!=d:
                r=F(c-a,b-d)
                if l<r<h:points.add(r)
    return max(min(a+b*r for a,b in selected)-min(a+b*r for a,b in full) for r in points)

def oracle(modes,low,high,g):
    k=min(len(modes),int(F(1)/g))
    return min(upper_envelope_gap(modes,selected,low,high)
               for n in range(1,k+1) for selected in combinations(modes,n))

class Exact(unittest.TestCase):
    def test_exact_tolerance_jumps(self):
        modes=((0,4),(1,1),(4,0))
        self.assertEqual(tuple(tolerance_frontier(modes,0,4,g)['tolerance']
                               for g in (F(1,3),F(1,2),F(2,3),F(1))),(0,1,1,1))
        self.assertEqual(tolerance_frontier(fixture(),1,2,F(1,2))['tolerance'],0)
        self.assertEqual(tolerance_frontier(fixture(),1,2,F(51,100))['tolerance'],1)

    def test_independent_literal_oracle(self):
        cases=(fixture(),((0,4),(1,1),(4,0)),((2,4),(3,3),(4,1),(7,0)),((1,0),))
        bands=((0,4),(1,2),(F(1,10),F(7,3)),(2,2))
        for modes,(l,h),g in product(cases,bands,(F(1,4),F(1,3),F(1,2),F(2,3),F(1))):
            got=tolerance_frontier(modes,l,h,g)
            self.assertEqual(got['tolerance'],oracle(modes,l,h,g))
            self.assertGreaterEqual(got['realized_confidence'],g)
            self.assertEqual(upper_envelope_gap(modes,tuple(m for m,_ in got['distribution']),l,h),got['tolerance'])
