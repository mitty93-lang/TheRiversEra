from fractions import Fraction as F
from itertools import product,combinations
import json,unittest
from pathlib import Path
from circlethrough import audit
class ExactTest(unittest.TestCase):
    def test_right_triangle_hypotenuse_center(self):
        self.assertEqual(audit(json.loads(Path('EXAMPLE.json').read_text())),json.loads(Path('EXAMPLE-RESULT.json').read_text()))
    def test_independent_parametric_circles(self):
        models=0
        for x,y,r in product(range(-4,5),range(-4,5),range(1,4)):
            q=[(F(x)+r*(1-t*t)/(1+t*t),F(y)+r*2*t/(1+t*t)) for t in map(F,[-2,-1,0,1,2])]
            for s in combinations(q,3):
                a=audit({'points':[list(map(str,p)) for p in s],'probes':[]})
                self.assertEqual((a['center'],a['radius_squared']),([str(x),str(y)],str(r*r)))
                models+=1
        self.assertEqual(models,2430)
    def test_reject_degenerate(self):
        with self.assertRaisesRegex(ValueError,'collinear'):
            audit(json.loads(Path('INVALID.json').read_text()))
