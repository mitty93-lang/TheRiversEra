import json,unittest,csv,io
from pathlib import Path
from decimal import Decimal,ROUND_HALF_UP
from breezeband import audit
raw=Path('duck-wind.csv').read_bytes()
class T(unittest.TestCase):
 def test_official_thresholds(self):
    h=b'utc,wspd_mps\n'
    for x,b in [('0',0),('0.5144',1),('11.3178',6),('14.4044',7),('32.9244',12)]:
     self.assertEqual(audit(h+b'2024-03-20T00:00Z,'+x.encode()+b'\n')['records'][0]['beaufort'],b)
 def test_all_observed(self):
    x=audit(raw);self.assertEqual(len(x['records']),240)
    for r in x['records']:
     k=int((Decimal(r['wspd_mps'])*3600/1852).quantize(Decimal(1),rounding=ROUND_HALF_UP))
     self.assertEqual(k,r['rounded_knots'])
 def test_missing(self):
    a=audit(b'utc,wspd_mps\n2024-03-20T00:00Z,99.0\n');self.assertEqual(a['missing'],1);self.assertIsNone(a['records'][0]['beaufort'])
 def test_negative(self):
    with self.assertRaises(ValueError):audit(b'utc,wspd_mps\n2024-03-20T00:00Z,-2\n')
 def test_duplicates(self):
    ls=raw.splitlines(keepends=True)
    with self.assertRaises(ValueError):audit(b''.join(ls[:2]+ls[1:]))
 def test_expected(self):self.assertEqual(audit(raw),json.loads(Path('EXAMPLE-RESULT.json').read_bytes()))
