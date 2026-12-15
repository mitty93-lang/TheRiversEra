import math,unittest
from atmospherereplay import run
class Atmosphere(unittest.TestCase):
    def test_noaa_published_height(self):
        r=run([0,5000])['reference_conditions']
        self.assertEqual(r[0]['pressure_pa'],101325)
        self.assertAlmostEqual(r[1]['pressure_pa'],54048,delta=2)
        self.assertAlmostEqual(r[1]['temperature_k'],255.676,places=3)
    def test_independent_midpoint_hydrostatic(self):
        for z in range(0,10001,100):
            h=6356766*z/(6356766+z)
            step=h/200
            integral=sum(step/(288.15-.0065*(i+.5)*step) for i in range(200))
            expected=101325*math.exp(-9.80665*.0289644/8.31432*integral)
            self.assertAlmostEqual(run([z])['reference_conditions'][0]['pressure_pa'],expected,delta=.02)
    def test_invalid(self):
        for x in (-1,10001,float("nan"),True):
            with self.assertRaises(ValueError):run([x])
