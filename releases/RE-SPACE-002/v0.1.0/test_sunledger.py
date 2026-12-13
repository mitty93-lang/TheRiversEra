"""Checks for geometry, numerical integration, units, and CLI behavior."""
import json
import math
from pathlib import Path
import subprocess
import sys
import unittest

import sunledger

ROOT = Path(__file__).parent


def sample():
    return json.loads((ROOT/'example.json').read_text())


class Tests(unittest.TestCase):
    def test_400_km_reference(self):
        d=sunledger.simulate(sample())
        self.assertAlmostEqual(d['period_s'],5553.624315,places=4)
        self.assertAlmostEqual(d['eclipse_duration_s'],2166.466725,places=5)
        self.assertAlmostEqual(d['sunlight_fraction'],0.6099003817707113)

    def test_midplane_independent_trig(self):
        _, half=sunledger.orbit(400,0)
        self.assertAlmostEqual(half,math.degrees(math.asin(6378.137/6778.137)))

    def test_nasa_chart_408km_duty_cycle(self):
        _, shadow=sunledger.orbit(408,0)
        self.assertAlmostEqual(1-shadow/180,0.61,delta=.01)
        for beta in (72,-72,90,-90):
            self.assertEqual(sunledger.orbit(400,beta)[1],0)

    def test_eclipse_threshold(self):
        cap=math.degrees(math.asin(6378.137 / 6778.137))
        self.assertGreater(sunledger.orbit(400,cap-.01)[1],0)
        self.assertEqual(sunledger.orbit(400,cap+.01)[1],0)

    def test_si_units_equivalent(self):
        d=sample()
        self.assertEqual(sunledger.simulate(d), sunledger.simulate(dict(d,altitude=400000,altitude_unit='m')))

    def test_single_collector_energy(self):
        d=sample();d['collectors'].pop()
        result=sunledger.simulate(d)
        n=result['scenarios']['nominal']
        self.assertAlmostEqual(n['total_generated_wh'],1502.544*(1-result['eclipse_fraction'])*result['period_s']/3600)
        self.assertAlmostEqual(n['energy_deficit_wh'],500*result['eclipse_duration_s']/3600)

    def test_independent_dense_phase_integration(self):
        d=sample();d['beta_deg']=26;d['collectors'][1]['phase_deg']=81;d['demand_w']=2000
        r=sunledger.simulate(d)
        radius=6378.137+400
        cos_beta=math.cos(math.radians(26))
        side=[math.radians(0),math.radians(81)]
        total=0
        for i in range(25000):
            t=2*math.pi*(i+.5)/25000
            light=0
            for phase in side:
                behind=cos_beta*math.cos(t+phase)
                if behind<=0 or radius*math.sqrt(1-behind**2)>=6378.137:
                    light+=1
            total+=max(0,2000-1502.544*light)
        self.assertAlmostEqual(r['scenarios']['nominal']['energy_deficit_wh'],total/25000*r['period_s']/3600,delta=.2)

    def test_staggering_eliminates_simultaneous_eclipse(self):
        d=sample()
        self.assertEqual(sunledger.simulate(d)['scenarios']['nominal']['energy_deficit_wh'],0)
        d['collectors'][1]['phase_deg']=0
        self.assertGreater(sunledger.simulate(d)['scenarios']['nominal']['energy_deficit_wh'],300)

    def test_thermal_sensitivity(self):
        s=sunledger.simulate(sample())['scenarios']
        self.assertGreater(s['cool']['total_generated_wh'],s['nominal']['total_generated_wh'])
        self.assertGreater(s['nominal']['total_generated_wh'],s['warm']['total_generated_wh'])

    def test_flux_inverse_square(self):
        self.assertAlmostEqual(sunledger.irradiance(2),1361/4)

    def test_back_facing_and_zero_load(self):
        d=sample();d['demand_w']=0
        for c in d['collectors']: c['incidence_deg']=125
        n=sunledger.simulate(d)['scenarios']['nominal']
        self.assertEqual(n['total_generated_wh'],0)
        self.assertEqual(n['served_load_time_fraction'],1)

    def test_reject_nonfinite_and_duplicate_ids(self):
        with self.assertRaises(ValueError):sunledger.simulate(dict(sample(),beta_deg=float('inf')))
        d=sample();d['collectors'][0]['id']=d['collectors'][1]['id']
        with self.assertRaises(ValueError):sunledger.simulate(d)
        with self.assertRaises(ValueError):json.loads('{"a":1,"a":2}',object_pairs_hook=sunledger.no_duplicates)

    def test_cli_matches_checked_example(self):
        command=[sys.executable,str(ROOT/'sunledger.py'),str(ROOT/'example.json')]
        result=subprocess.run(command,capture_output=True,check=True,text=True)
        expected=json.loads((ROOT/'example-output.json').read_text())
        actual=json.loads(result.stdout)
        self.assertAlmostEqual(actual['period_s'],expected['period_s'],places=8)
        self.assertAlmostEqual(actual['scenarios']['nominal']['total_generated_wh'],
                               expected['scenarios']['nominal']['total_generated_wh'],places=8)
        failure=subprocess.run(command[:-1]+[str(ROOT/'nonexistent.json')],capture_output=True,text=True)
        self.assertEqual(failure.returncode,2)
        self.assertFalse(failure.stdout)


if __name__=='__main__':
    unittest.main()
