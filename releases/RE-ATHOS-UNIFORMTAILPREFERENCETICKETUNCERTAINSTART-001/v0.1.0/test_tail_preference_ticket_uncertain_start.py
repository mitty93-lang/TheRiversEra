import unittest
from itertools import product
from fractions import Fraction as F
from tail_preference_ticket_uncertain_start import earliest_uncertain
class Exact(unittest.TestCase):
    def test_width_changes_start(self):
        self.assertEqual(earliest_uncertain(3,14,3,1,F(3,10)),15)
        self.assertEqual(earliest_uncertain(3,14,3,2,F(3,10)),18)
        self.assertIsNone(earliest_uncertain(3,14,3,1,F(1,3)))
    def test_literal_uncertainty_oracle(self):
        for k,low,s,w,g in product(range(1,7),(1,8,14),(1,2,3,5),(0,1,2,9),(F(1,4),F(3,10),F(1,3),F(1))):
            good=lambda b: all(F(v//k,v)>=g for v in (b+x+j*s for x in range(w+1) for j in range(k+1)))
            self.assertEqual(earliest_uncertain(k,low,s,w,g),next((b for b in range(low,low+100) if good(b)),None))
