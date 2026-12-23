from fractions import Fraction as F
import json
from pathlib import Path
import subprocess,sys,unittest
from planar import measure
R=Path(__file__).resolve().parent
def d(pts):return dict(unit='cm',vertices=[[str(x),str(y)] for x,y in pts])
class Tests(unittest.TestCase):
    def test_l_shape_independent_rectangles(self):
        obj=json.loads((R/'example.json').read_bytes());a=measure(obj)
        pieces=[(4,F(2),F(1,2)),(2,F(1,2),F(2))]
        total=sum(z for z,_,_ in pieces)
        cx=sum(z*x for z,x,_ in pieces)/total;cy=sum(z*y for z,_,y in pieces)/total
        self.assertEqual((a['area_exact'],a['centroid_exact']),(str(total),[str(cx),str(cy)]))
    def test_reversed_and_translated(self):
        r=measure(d([(0,0),(4,0),(0,3)]))
        s=measure(d([(5,5),(9,2),(5,2)]))
        self.assertEqual(r['area_exact'],s['area_exact'])
        self.assertEqual(r['vertex_order'],'counterclockwise');self.assertEqual(s['vertex_order'],'clockwise')
        self.assertEqual(list(map(F,s['centroid_exact'])),[F(r['centroid_exact'][0])+5,F(r['centroid_exact'][1])+2])
    def test_cross_touch_and_backtrack_rejected(self):
        cases=[[(0,0),(3,3),(0,3),(3,0)],[(0,0),(4,0),(4,3),(2,0),(0,3)],[(0,0),(4,0),(2,0),(4,4),(0,4)]]
        for a in cases:
            with self.subTest(a=a),self.assertRaises(ValueError):measure(d(a))
    def test_collinear_forward_ok(self):
        self.assertEqual(measure(d([(0,0),(1,0),(2,0),(2,2),(0,2)]))['area_exact'],'4')
    def test_duplicate_and_bad_inputs(self):
        for x in (d([(0,0),(1,0),(0,0)]),d([('NaN',0),(0,1),(1,0)]),d([(0,0),(1,1)])):
            with self.assertRaises(ValueError):measure(x)
    def test_cli(self):
        cmd=[sys.executable,str(R/'planar.py')]
        a=subprocess.run(cmd+[str(R/'example.json')],check=True,capture_output=True)
        self.assertEqual(a.stdout,(R/'EXPECTED.json').read_bytes())
        a=subprocess.run(cmd+[str(R/'missing')],capture_output=True)
        self.assertEqual((a.returncode,a.stdout),(2,b''))
