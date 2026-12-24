from fractions import Fraction as F
from pathlib import Path
import json
import subprocess
import sys
import unittest
from trend import fit


def f(x):
    return fit({"samples":x})

class Tests(unittest.TestCase):
    def test_reference_outlier(self):
        r=f([[0,1],[1,3],[2,5],[3,7],[4,42]])
        self.assertEqual(r["pair_slopes"],10)
        # Six original inlier pairs have slope 2; the outlier creates four larger slopes.
        self.assertEqual(r["median_slope"]["slope"],"2")
        self.assertEqual(r["median_slope"]["intercept"],"1")
        # Independent normal equations: 5b+10s=58, 10b+30s=202.
        self.assertEqual(r["least_squares"]["slope"],"43/5")
        self.assertEqual(r["least_squares"]["intercept"],"-28/5")
    def test_exact_line_invariance(self):
        for s in range(-4,5):
            for b in range(-4,5):
                r=f([[x,s*x+b] for x in (-17,-2,0,2,19)])
                for k in ("least_squares","median_slope"):
                    self.assertEqual((r[k]["slope"],r[k]["intercept"],r[k]["residual_mad"]),(str(s),str(b),"0"))
    def test_duplicate_x_and_permutation(self):
        x=[[0,1],[0,2],[2,5],[3,7]]
        self.assertEqual(f(x),f(x[::-1]))
        self.assertEqual(f(x)["equal_position_pairs_skipped"],1)
    def test_affine_shift(self):
        x=[[1,0],[3,4],[5,5],[7,2],[9,90]]
        a,b=f(x),f([[p+100,v-4] for p,v in x])
        for k in ("least_squares","median_slope"):
            self.assertEqual(a[k]["slope"],b[k]["slope"])
            self.assertEqual(F(b[k]["intercept"]),F(a[k]["intercept"])-4-100*F(a[k]["slope"]))
    def test_bad_input(self):
        for x in ([],[[1,2],[1,4]],[[1,2],[3,True]],[[1,2],[3,4.1]],[[1,2],[3,"1/0"]]):
            with self.assertRaises((ValueError,ZeroDivisionError)): f(x)
    def test_actual_cli(self):
        p=Path(__file__).parent
        r=subprocess.check_output([sys.executable,str(p/"trend.py"),str(p/"example.json")])
        self.assertEqual(json.loads(r),json.loads((p/"EXPECTED.json").read_text()))

if __name__=="__main__":
    unittest.main()
