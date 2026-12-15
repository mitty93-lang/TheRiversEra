import json,unittest
from pathlib import Path
from ringdocket import audit,number
class Rings(unittest.TestCase):
    def test_rfc_example(self):
        r=audit(json.loads(Path('EXAMPLE.json').read_text(),parse_float=number))
        self.assertEqual(r,json.loads(Path('EXAMPLE-RESULT.json').read_text()))
    def test_generated_rectangles(self):
        for x in range(-50,51):
            for y in (0,10):
                p=[[x,y],[x+1,y],[x+1,y+1],[x,y+1],[x,y]]
                self.assertEqual(audit({'type':'Polygon','coordinates':[p]})['rings'][0]['winding'],'ccw')
                self.assertEqual(audit({'type':'Polygon','coordinates':[p[::-1]]})['rings'][0]['status'],'unexpected_winding')
    def test_seam_and_open(self):
        for p,flag in (([[179,0],[-179,0],[-179,1],[179,0]],'antimeridian_review'),([[0,0],[2,0],[0,2],[1,1]],'unclosed')):
            self.assertEqual(audit({'type':'Polygon','coordinates':[p]})['rings'][0]['status'],flag)
    def test_bad(self):
        with self.assertRaises(ValueError):audit(json.loads(Path('INVALID.json').read_text()))
