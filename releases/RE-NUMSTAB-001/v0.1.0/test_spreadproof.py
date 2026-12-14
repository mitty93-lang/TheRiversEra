import json,unittest
from pathlib import Path
from decimal import Decimal as D
from spreadproof import audit
m=Path('Michelso.dat').read_bytes();n=Path('NumAcc4.dat').read_bytes()
class T(unittest.TestCase):
 def test_observed_NIST(self):
    r=audit(m);self.assertEqual(r['count'],100)
    for key,v in [('mean','299.852400000000'),('sample_stddev','0.0790105478190518'),('lag1_autocorrelation','0.535199668621283')]:
     self.assertEqual(D(r[key]).quantize(D(v)),D(v))
 def test_generated_stress_control(self):
    r=audit(n);self.assertEqual(r['count'],1001)
    self.assertEqual((r['mean'],r['sample_stddev'],r['lag1_autocorrelation']),('10000000.2','0.1','-0.999'))
 def test_exact_small(self):
    r=audit(b'1\n2\n3\n');self.assertEqual((r['mean'],r['sample_variance'],r['sample_stddev']),('2','1','1'))
 def test_constant(self):self.assertIsNone(audit(b'3\n3\n')['lag1_autocorrelation'])
 def test_malformed(self):
    for bad in (b'1\nnope\n',b'1\n',b'inf\n2\n'):
     with self.assertRaises(ValueError):audit(bad)
 def test_expected(self):self.assertEqual(audit(m),json.loads(Path('EXAMPLE-RESULT.json').read_bytes()))
