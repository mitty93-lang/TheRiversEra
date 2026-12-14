import json,unittest
from pathlib import Path
from decimal import Decimal as D
from pricebasis import audit
raw=Path('bls-2023-2024.csv').read_bytes()
class T(unittest.TestCase):
 def test_actual(self):
    r=audit(raw,'2023-12')['records'];self.assertEqual(len(r),24)
    self.assertEqual((r[11]['index'],r[-1]['index']),('306.746','315.605'))
    self.assertEqual(D(r[-1]['same_month_year_ago_percent']).quantize(D('.1')),D('2.9'))
 def test_independent_basis(self):
    r=audit(raw,'2023-12')['records'];self.assertEqual(r[11]['rebased_100'],'100.000000')
    self.assertEqual(D(r[-1]['rebased_100']),(D(315605)*100/D(306746)).quantize(D('.000001')))
 def test_gap(self):
    x=b''.join(l for l in raw.splitlines(keepends=True) if not l.startswith(b'2023-11,'))
    r={v['month']:v for v in audit(x,'2023-12')['records']};self.assertEqual(r['2023-12']['missing_months_after_prior'],1)
    self.assertIsNone(r['2024-11']['same_month_year_ago_percent'])
 def test_duplicate(self):
    with self.assertRaises(ValueError):audit(raw+raw.splitlines(keepends=True)[-1],'2023-12')
 def test_missing_base_or_bad_series(self):
    with self.assertRaises(ValueError):audit(raw,'2021-01')
    with self.assertRaises(ValueError):audit(raw.replace(b'CUUR',b'CUSR',1),'2023-12')
 def test_snapshot(self):
    self.assertEqual(audit(raw,'2023-12'),json.loads(Path('EXAMPLE-RESULT.json').read_bytes()))
