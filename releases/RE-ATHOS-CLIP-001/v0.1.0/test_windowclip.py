from fractions import Fraction as F
from itertools import product
import json,unittest
from pathlib import Path
from windowclip import audit,clip
class ClipTest(unittest.TestCase):
    def test_golden(self):
        self.assertEqual(audit(json.loads(Path('EXAMPLE.json').read_text())),json.loads(Path('EXAMPLE-RESULT.json').read_text()))
    def test_independent_boundary_candidates(self):
        box=(0,0,2,2)
        for coords in product(range(-2,5),repeat=4):
            a=tuple(map(F,coords[:2]));b=tuple(map(F,coords[2:]))
            ts=[F(0),F(1)]
            for axis,border in [(0,0),(1,0),(0,2),(1,2)]:
                if a[axis]!=b[axis]:ts.append((border-a[axis])/(b[axis]-a[axis]))
            def point(t):return tuple(x+t*(y-x) for x,y in zip(a,b))
            q=[t for t in ts if 0<=t<=1 and all(0<=x<=2 for x in point(t))]
            self.assertEqual(clip(box,a,b),[point(min(q)),point(max(q))] if q else None)
    def test_invalid(self):
        with self.assertRaises(ValueError):audit(json.loads(Path('INVALID.json').read_text()))
