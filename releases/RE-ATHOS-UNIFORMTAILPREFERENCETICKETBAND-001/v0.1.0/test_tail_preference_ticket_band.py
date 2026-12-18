from fractions import Fraction as F
from tail_preference_ticket_band import band,max_cover
import unittest
class Exact(unittest.TestCase):
    def test_interior_witness(self):
        self.assertEqual(band(3,13,16),(F(2,7),14))
        self.assertEqual(max_cover(13,16,F(3,10)),2)
        self.assertEqual(max_cover(18,24,F(3,10)),3)
    def test_independent_literal_scan(self):
        for l in range(1,24):
            for h in range(l,l+12):
                for k in range(1,14):
                    val,n=band(k,l,h)
                    scores={j:F(j//k,j) for j in range(l,h+1)}
                    self.assertEqual(val,min(scores.values()))
                    self.assertEqual(val,scores[n])
                for g in (F(1,4),F(3,10),F(1,3),F(3,4)):
                    expected=max(k for k in range(1,l+1) if all(F(i//k,i)>=g for i in range(l,h+1)))
                    self.assertEqual(max_cover(l,h,g),expected)
