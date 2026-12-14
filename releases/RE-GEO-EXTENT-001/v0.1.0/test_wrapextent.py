import json,unittest,itertools
from pathlib import Path
from wrapextent import audit
raw=Path('fiji-example.json').read_bytes()
def sample(points,bbox=None):
    x=dict(type='MultiPoint',coordinates=points)
    if bbox is not None:x['bbox']=bbox
    return json.dumps(x).encode()
class T(unittest.TestCase):
 def test_RFC7946(self):
    r=audit(raw);self.assertEqual(r['computed_bbox'],[177,-20,-178,-16]);self.assertEqual(r['longitude_span_deg'],5);self.assertTrue(r['declared_contains_all'])
 def test_complement(self):
    r=audit(raw.replace(b'"bbox":[177,-20,-178,-16]',b'"bbox":[-178,-20,177,-16]'))
    self.assertEqual(r['declared_span_deg'],355)
 def test_bad_declared_extent(self):
    self.assertFalse(audit(sample([[179,1],[-179,5]],[179,1,180,5]))['declared_contains_all'])
 def test_independent_enumeration(self):
    for xs in itertools.combinations(range(-180,180,30),3):
     want=min(max((b-a)%360 for b in xs) for a in xs)
     self.assertEqual(audit(sample([[x,1] for x in xs]))['longitude_span_deg'],want)
 def test_tie_and_identical_dateline(self):
    self.assertTrue(audit(sample([[0,0],[180,0]]))['tied_minimal_extent'])
    self.assertEqual(audit(sample([[180,0],[-180,0]]))['longitude_span_deg'],0)
 def test_invalid_and_nonpoint(self):
    with self.assertRaises(ValueError):audit(sample([[181,1]]))
    with self.assertRaises(ValueError):audit(b'{"type":"LineString","coordinates":[[0,0],[1,1]]}')
 def test_usgs_point_projection(self):
    x=json.loads(Path('usgs-original.geojson').read_bytes())
    expected=x['features'][0]['geometry']['coordinates'][:2]
    r=audit(Path('usgs-point.json').read_bytes())
    self.assertEqual(r['computed_bbox'],expected+expected)
