from fractions import Fraction as F
import json,unittest
from pathlib import Path
from grainmassbalance import audit
class TestMass(unittest.TestCase):
    def test_purdue_example(self):
        a=audit(json.loads(Path('EXAMPLE.json').read_text()))
        self.assertEqual(a,json.loads(Path('EXAMPLE-RESULT.json').read_text()))
        self.assertAlmostEqual(float(F(a['batches'][0]['water_only_mass_removed'])),112.43,places=2)
    def test_independently_constructed_water_weights(self):
        for dry in range(1,13):
            for w0 in range(2,13):
                for w1 in range(w0):
                    a=audit([[dry+w0,str(F(100*w0,dry+w0)),str(F(100*w1,dry+w1)),dry+w1]])['batches'][0]
                    self.assertEqual((a['water_only_final_mass'],a['water_only_mass_removed'],a['observed_minus_initial_dry_mass']),(str(dry+w1),str(w0-w1),'0'))
    def test_invalid_and_discrepancy(self):
        self.assertEqual(audit([[100,20,0,79]])['batches'][0]['observed_minus_initial_dry_mass'],'-1')
        with self.assertRaises(ValueError):audit(json.loads(Path('INVALID.json').read_text()))
