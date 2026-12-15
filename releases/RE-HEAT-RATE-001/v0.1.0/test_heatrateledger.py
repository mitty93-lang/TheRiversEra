import json,unittest
from pathlib import Path
from fractions import Fraction as F
from heatrateledger import review
class Rates(unittest.TestCase):
    def test_eia_faq(self):
        out=review([[2022,'example',7500],[2023,'example',10500]])['series']['example']
        self.assertEqual([F(t['apparent_efficiency_percent']) for t in out],[F(3412,75),F(3412,105)])
    def test_eia_table_exact_change(self):
        x=review(json.loads(Path('EXAMPLE.json').read_text()))['series']
        n=x['natural_gas']
        self.assertEqual([v['heat_rate_btu_per_net_kwh'] for v in n],[7740,7721,7754])
        q=F(n[-1]['year_over_year_percentage_points'])
        self.assertEqual(q*7754*7721,341200*(7721-7754))
    def test_independent_energy_identity(self):
        for r in range(4000,14000,47):
            q=F(review([[2020,'source',r]])['series']['source'][0]['apparent_efficiency_percent'])
            self.assertEqual(q*r/100,3412)
    def test_missing_year_and_duplicate(self):
        x=review([[2020,'s',10000],[2022,'s',10001]])['series']['s']
        self.assertIsNone(x[-1]['year_over_year_percentage_points'])
        with self.assertRaisesRegex(ValueError,'duplicate'):review(json.loads(Path('INVALID.json').read_text()))
