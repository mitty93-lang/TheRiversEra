import json
import subprocess
import sys
import unittest
from fractions import Fraction as F
from polymoment import measure

def m(p): return measure([tuple(map(F,x)) for x in p])

class Tests(unittest.TestCase):
    def test_l_shape_disjoint_rectangles(self):
        p=[(0,0),(3,0),(3,1),(1,1),(1,3),(0,3)]
        r=m(p)
        self.assertEqual(r["area_exact"],"5")
        self.assertEqual(list(map(F,r["centroid_exact"])),[(F(3)*F(3,2)+F(2)*F(1,2))/5,(F(3)*F(1,2)+F(2)*2)/5])
    def test_boxes_independent(self):
        for a in range(1,8):
            for b in range(1,8):
                r=m([(0,0),(a,0),(a,b),(0,b)])
                self.assertEqual(r["area_exact"],str(a*b))
                self.assertEqual(r["centroid_exact"],[str(F(a,2)),str(F(b,2))])
    def test_triangle_median(self):
        self.assertEqual(m([(0,0),(2,0),(0,1)])["centroid_exact"],["2/3","1/3"])
    def test_reversal_and_close(self):
        p=[(0,0),(2,0),(0,1)]
        self.assertEqual(m(p+[p[0]]),m(p))
        self.assertEqual(m(list(reversed(p)))["orientation"],"clockwise")
    def test_crossing(self):
        with self.assertRaises(ValueError): m([(0,0),(3,3),(0,3),(3,0)])
    def test_fold(self):
        with self.assertRaises(ValueError): m([(0,0),(3,0),(1,0),(1,2)])
    def test_cli(self):
        r=json.loads(subprocess.check_output([sys.executable,"-B","polymoment.py","example.csv"]))
        self.assertEqual(r["centroid_exact"],["11/10","11/10"])
