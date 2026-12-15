import math,json,unittest
from pathlib import Path
from sievedocket import report
class Sieve(unittest.TestCase):
    def test_published(self):
        q=report(json.loads(Path('EXAMPLE.json').read_text()))['results']
        self.assertEqual((q[0]['status'],q[1]['diameter_mm']),('outside','0.125'))
        self.assertAlmostEqual(float(q[2]['diameter_mm']),.25*(.35/.25)**(3/9),places=12)
    def test_exact_geometric_oracle(self):
        for base in range(1,101):
            q=report({'sieves_mm_pct':[[base,20],[4*base,80]],'percentiles':[50]})['results'][0]
            self.assertEqual(float(q['diameter_mm']),base*2)
    def test_plateau_and_invalid(self):
        p=report({'sieves_mm_pct':[[1,20],[2,50],[3,50],[4,90]],'percentiles':[50]})['results'][0]
        self.assertEqual((p['status'],p['diameter_mm'],p['sieve_bounds_mm']),('plateau',None,['2','3']))
        with self.assertRaises(ValueError):report(json.loads(Path('INVALID.json').read_text()))
