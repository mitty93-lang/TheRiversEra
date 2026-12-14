import json,subprocess,sys,unittest
from decimal import Decimal as D
from fractions import Fraction
from pathlib import Path
from foottrace import convert
p=Path('benchmark.csv'); raw=p.read_bytes()
class Tests(unittest.TestCase):
 def test_published(self):
    expected=['0.3048','0.304800609601','4046.8564224','4046.872609874','1233.48183754752','1233.489238468149']
    for r,w in zip(convert(raw)['records'],expected):
     d=D(w);self.assertEqual(D(r['si']).quantize(d),d)
 def test_exact(self):self.assertEqual(Fraction(convert(raw)['records'][1]['exact_si']),Fraction(1200,3937))
 def test_ambiguity(self):
    with self.assertRaises(ValueError):convert(raw.replace(b'us-survey',b'',1))
 def test_duplicate(self):
    with self.assertRaises(ValueError):convert(raw+raw.splitlines(keepends=True)[1])
 def test_dimensions(self):self.assertEqual([x['si_unit'] for x in convert(raw)['records']],['m','m','m2','m2','m3','m3'])
 def test_cli(self):
    x=subprocess.check_output([sys.executable,'-B','foottrace.py',str(p)])
    self.assertEqual(json.loads(x),json.loads(Path('EXAMPLE-RESULT.json').read_text()))
