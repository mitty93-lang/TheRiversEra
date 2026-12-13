"""Independent reference, unit conversion, error and CLI validation."""
import json
import math
from pathlib import Path
import subprocess
import sys
import unittest

import airloop as a

ROOT=Path(__file__).parent


def sample():
    return json.loads((ROOT/'example.json').read_bytes())


class Tests(unittest.TestCase):
    def test_reference_decay_half_life(self):
        r=a.segment(1200,400,0,math.log(2),1,800)
        self.assertAlmostEqual(r[0],800)
        self.assertAlmostEqual(r[2],1)

    def test_constant_generation_equilibrium(self):
        end, integral, above, crossing=a.segment(520,420,100,1,2,500)
        self.assertEqual((end,integral,above,crossing),(520,1040,2,None))

    def test_closed_form_independent(self):
        y,b,g,k,t=720,420,165,1.35,1.21
        eq=b+g/k
        expected=eq+(y-eq)*math.exp(-k*t)
        area=eq*t+(y-eq)*(1-math.exp(-k*t))/k
        r=a.segment(y,b,g,k,t,700)
        self.assertAlmostEqual(r[0],expected,places=10)
        self.assertAlmostEqual(r[1],area,places=10)

    def test_numerical_euler_sanity(self):
        y,b,g,k,t=680,402,315,.85,3
        result=y
        dt=t/20000
        for _ in range(20000):
            result+=dt*(g+k*(b-result))
        self.assertAlmostEqual(a.segment(y,b,g,k,t,700)[0],result,delta=.01)

    def test_zero_flow_and_limit(self):
        zero=a.segment(500,420,100,0,2,600)
        self.assertEqual(zero,(700,1200,1,1))
        near=a.segment(500,420,100,1e-15,2,600)
        for n,z in zip(near,zero):
            self.assertAlmostEqual(n,z,places=10)

    def test_decay_threshold_half_interval(self):
        self.assertAlmostEqual(a.segment(1200,400,0,math.log(2),2,800)[2],1)

    def test_airflow_units(self):
        for u,n in [('m3/h',180),('L/s',50),('ACH',1.8)]:
            self.assertAlmostEqual(a.airflow({'value':n,'unit':u},100),180)

    def test_volume_units(self):
        d=sample()
        metric=a.audit(d)['baseline']['end_ppm']
        d['room']={'value':100/.028316846592,'unit':'ft3'}
        self.assertAlmostEqual(a.audit(d)['baseline']['end_ppm'],metric)

    def test_baseline_and_staged_numbers(self):
        d=a.audit(sample())
        self.assertAlmostEqual(d['baseline']['end_ppm'],861.265275,places=4)
        self.assertAlmostEqual(d['staged']['end_ppm'],704.662273,places=4)
        self.assertLess(d['staged']['threshold_minutes'],d['baseline']['threshold_minutes'])
        self.assertEqual(d['baseline']['stages'][0]['end_ppm'],d['baseline']['stages'][1]['start_ppm'])

    def test_invalid_ranges_and_fields(self):
        for k,v in [('threshold_ppm',True),('outdoor_ppm',float('inf')),('room',{'value':1,'unit':'x'})]:
            with self.subTest(k=k),self.assertRaises(ValueError):
                a.audit({**sample(),k:v})
        with self.assertRaises(ValueError):
            json.loads('{"room":1,"room":2}',object_pairs_hook=a.pairs)

    def test_reject_undiluted_regime(self):
        d=sample();d['stages'][0]['occupants']=100000
        with self.assertRaisesRegex(ValueError,'tracer'):
            a.audit(d)

    def test_actual_cli(self):
        p=subprocess.run([sys.executable,str(ROOT/'airloop.py'),str(ROOT/'example.json')],check=True,capture_output=True)
        self.assertEqual(json.loads(p.stdout),json.loads((ROOT/'example-output.json').read_bytes()))
        bad=subprocess.run([sys.executable,str(ROOT/'airloop.py'),str(ROOT/'not-present.json')],capture_output=True)
        self.assertEqual(bad.returncode,2)
        self.assertFalse(bad.stdout)


if __name__=='__main__':
    unittest.main()
