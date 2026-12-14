import json
from fractions import Fraction as F
from pathlib import Path
import unittest
from loopcentroid import measure

class TestCentroid(unittest.TestCase):
    def setUp(self):
        self.d=json.loads(Path('PARABOLA.json').read_text())
    def test_graph_integrals(self):
        # Independent slices under h=x(1-x) on [0,1]: integrate  h, x*h, h*h/2.
        a=F(1,2)-F(1,3)
        mx=F(1,3)-F(1,4)
        my=(F(1,3)-F(1,2)+F(1,5))/2
        v=measure(self.d)
        self.assertEqual(v['signed_area'],str(-a))
        self.assertEqual(v['first_moments_xy'],[str(-mx),str(-my)])
        self.assertEqual(v['centroid_xy'],[str(mx/a),str(my/a)])
    def test_reverse(self):
        v=measure({'segments':[s[::-1] for s in self.d['segments'][::-1]]})
        self.assertEqual((v['orientation'],v['signed_area'],v['centroid_xy']),('ccw','1/6',['1/2','1/10']))
    def test_scale_translate(self):
        s=[[[str(2*F(x)+4),str(3*F(y)-7)] for x,y in t] for t in self.d['segments']]
        v=measure({'segments':s})
        self.assertEqual((v['signed_area'],v['centroid_xy']),('-1',['5','-67/10']))
    def test_unclosed(self):
        self.d['segments'].pop()
        with self.assertRaisesRegex(ValueError,'close'): measure(self.d)
    def test_degenerate(self):
        with self.assertRaisesRegex(ValueError,'signed area is zero'):
            measure(json.loads(Path('DEGENERATE.json').read_text()))
    def test_no_float(self):
        self.d['segments'][0][1][0]=0.33
        with self.assertRaisesRegex(ValueError,'exact'): measure(self.d)
