import json, math, unittest
from pathlib import Path
from thermistorledger import review
class ThermistorTests(unittest.TestCase):
    def setUp(self):
        self.case=json.loads(Path('EXAMPLE.json').read_text())
    def test_exact_anchors_and_outside(self):
        self.assertEqual(review(self.case),json.loads(Path('EXAMPLE-RESULT.json').read_text()))
    def test_holdout(self):
        q=json.loads(Path('HOLDOUT.json').read_text())
        found=review(dict(self.case,resistance_ohms=[r for t,r in q]))['readings']
        self.assertLess(max(abs(float(g['temperature_c'])-t) for g,(t,r) in zip(found,q)),0.05)
    def test_independent_forward(self):
        a,b=0,85
        beta=3435
        phys=lambda t:10000*math.exp(beta*(1/(273.15+t)-1/298.15))
        r=review({'anchors':[[a,f'{phys(a):.10f}'],[b,f'{phys(b):.10f}']],
            'resistance_ohms':[f'{phys(i):.10f}' for i in range(86)]})['readings']
        self.assertTrue(all(abs(float(g['temperature_c'])-i)<0.000002 for i,g in enumerate(r)))
    def test_invalid(self):
        with self.assertRaisesRegex(ValueError,'decrease'):
            review(json.loads(Path('INVALID.json').read_text()))
