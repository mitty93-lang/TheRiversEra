import json,unittest
from pathlib import Path
from decimal import Decimal as D
from pixelunits import audit
raw=Path('samples.csv').read_bytes()
class Tests(unittest.TestCase):
 def test_usgs(self):
    a,b,z=audit(raw)['records']
    self.assertEqual(D(a['value']).quantize(D('.001')),D('.313'))
    self.assertEqual(D(b['value']).quantize(D('.1')),D('302.6'))
    self.assertIsNone(z['value'])
 def test_independent_exact(self):
    self.assertEqual(D(audit(raw)['records'][0]['value']),D(18639*275-2000000)/10000000)
    self.assertEqual(D(audit(raw)['records'][1]['value']),D(44947*341802+14900000000)/100000000)
 def test_bounds(self):
    for dn in (b'-1',b'65536',b'2.3'):
     with self.assertRaises(ValueError):audit(raw.replace(b'18639',dn))
 def test_duplicate(self):
    with self.assertRaises(ValueError):audit(raw+raw.splitlines(keepends=True)[1])
 def test_wrong_product(self):
    with self.assertRaises(ValueError):audit(raw.replace(b'surface-reflectance',b'unknown'))
 def test_expected(self):self.assertEqual(audit(raw),json.loads(Path('EXAMPLE-RESULT.json').read_bytes()))
