import unittest
from fractions import Fraction as F
from itertools import product
from tail_preference_ticket_stride import band_stride,all_future_stride
class Exact(unittest.TestCase):
    def test_alignment_changes_guarantee(self):
        self.assertEqual(band_stride(3,13,16,1),(F(2,7),14))
        self.assertEqual(band_stride(3,13,16,3),(F(4,13),13))
        self.assertEqual(all_future_stride(3,13,3),(F(4,13),13))
        self.assertEqual(all_future_stride(3,15,3),(F(1,3),15))
    def test_literal_enumeration(self):
        for k,l,d,width in product(range(1,9),range(1,13),range(1,8),(0,3,17,71)):
            seq=tuple(range(l,l+width+1,d))
            self.assertEqual(band_stride(k,l,l+width,d),min((F(n//k,n),n) for n in seq))
            self.assertEqual(all_future_stride(k,l,d),min((F(n//k,n),n) for n in range(l,l+100*d,d)))
