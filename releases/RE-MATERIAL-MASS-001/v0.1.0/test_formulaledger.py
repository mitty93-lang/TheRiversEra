import json,subprocess,sys,unittest
from decimal import Decimal as D
from pathlib import Path
from formulaledger import parse,calculate
data=Path('weight-facts.csv').read_bytes()
class FormulaTests(unittest.TestCase):
    def test_nist_webbook_controls(self):
        public=json.loads(Path('SOURCE-BENCHMARK.json').read_text())
        entries=calculate(data,['CaCO3','SiO2'])['results']
        for result,kind in zip(entries,('calcite','quartz')):
            expected=D(public[kind]['published_molecular_weight'])
            self.assertLessEqual(D(result['low_g_per_mol']),expected)
            self.assertLessEqual(expected,D(result['high_g_per_mol']))
    def test_independent_decimal_mass(self):
        r=calculate(data,['CaCO3'])['results'][0]
        self.assertEqual(D(r['low_g_per_mol']),D('40.078')+D('12.0096')+3*D('15.99903'))
        self.assertEqual(D(r['high_g_per_mol']),D('40.078')+D('12.0116')+3*D('15.99977'))
    def test_group_and_hydrate(self):
        self.assertEqual(parse('Ca(OH)2'),{'Ca':1,'O':2,'H':2})
        self.assertEqual(parse('CaSO4·2H2O'),{'Ca':1,'S':1,'O':6,'H':4})
        self.assertEqual(parse('CaSO4.2H2O'),parse('CaSO4·2H2O'))
    def test_malformed_and_limits(self):
        for f in ('Ca(OH','Ca)O','Ca()','Ca0','2Ca','CaSO4·2','Ca(OH)999999·999999H2O999999','H..O'):
            with self.subTest(f=f),self.assertRaises(ValueError):parse(f)
    def test_unavailable_elements(self):
        with self.assertRaisesRegex(ValueError,'absent'):calculate(data,['He'])
    def test_no_duplicate_weights(self):
        with self.assertRaisesRegex(ValueError,'duplicate'):
            calculate(data+data.splitlines(keepends=True)[1],['CaCO3'])
    def test_cli(self):
        v=subprocess.check_output([sys.executable,'-B','formulaledger.py','weight-facts.csv','CaCO3','SiO2','CaSO4·2H2O','Ca(OH)2'])
        self.assertEqual(json.loads(v),json.loads(Path('EXAMPLE-RESULT.json').read_text()))
