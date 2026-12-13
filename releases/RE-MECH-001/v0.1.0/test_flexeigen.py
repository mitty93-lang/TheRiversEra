import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
import unittest
import flexeigen as f

P=Path(__file__).parent

def sample():return json.loads((P/'example.json').read_text())

class Tests(unittest.TestCase):
    def test_nasa_roots(self):
        for i,w in enumerate((1.875,4.694),1):
            self.assertAlmostEqual(f.mode_root(i),w,delta=.001)

    def test_characteristic_residual(self):
        for n in range(1,7):
            b=f.mode_root(n)
            self.assertAlmostEqual(math.cos(b)+1/math.cosh(b),0,places=13)

    def test_unit_conversion(self):
        a=sample();b=sample();b.update(length=.5,length_unit='m',section={'type':'rectangle','width':.025,'height':.008})
        self.assertEqual(f.beam(a),f.beam(b))

    def test_doubling_length_quarters_frequency(self):
        d=sample();a=f.beam(d);d['length']*=2;b=f.beam(d)
        self.assertAlmostEqual(a['modes'][0]['frequency_hz'],4*b['modes'][0]['frequency_hz'])

    def test_closed_form_uniform_and_point(self):
        r=f.beam(sample());rigidity=69e9*.025*.008**3/12
        self.assertAlmostEqual(r['point_force_tip_m'],.5**3/(3*rigidity))
        self.assertAlmostEqual(r['uniform_load_tip_m'],2*.5**4/(8*rigidity))
        self.assertAlmostEqual(r['point_force_tip_m']+r['uniform_load_tip_m'],r['combined_tip_m'])

    def test_independent_static_curvature_integration(self):
        d=sample();L=.5;rr=f.beam(d);n=10000;dx=L/n
        # Integrate signed distributed-load and point-load moment times the unit-load moment.
        expected=sum((L-x)*(d['point_force_n']*(L-x)+d['uniform_load_n_m']*(L-x)**2/2)
                     for x in ((i+.5)*dx for i in range(n)))*dx/rr['bending_rigidity_nm2']
        self.assertAlmostEqual(rr['combined_tip_m'],expected,places=10)

    def test_tube_and_diagnostics(self):
        d=sample();d['section']={'type':'tube','outer_diameter':80,'inner_diameter':60}
        r=f.beam(d)
        self.assertAlmostEqual(r['second_moment_m4'],math.pi*(.08**4-.06**4)/64)
        self.assertIn('non_slender_geometry',r['model_diagnostics'])
        d['point_force_n']=1e7
        self.assertIn('small_deflection_assumption_at_risk',f.beam(d)['model_diagnostics'])

    def test_modes_fixed_end_and_nodes(self):
        a=f.beam(sample())['modes']
        for r in a:
            self.assertAlmostEqual(r['normalized_shape'][0],0,places=12)
            self.assertEqual(r['normalized_shape'][-1],1)
        self.assertTrue(all(p>=-1e-12 for p in a[0]['normalized_shape']))
        self.assertLess(min(a[1]['normalized_shape']),0)

    def test_bad_model_inputs(self):
        for override in (dict(modes=True),dict(length_unit='in'),dict(length=float('inf')),
                         dict(sample_positions=[0,0]),dict(section={'type':'tube','outer_diameter':20,'inner_diameter':25})):
            with self.assertRaises(ValueError):f.beam({**sample(),**override})

    def test_cli_and_failure(self):
        p=subprocess.run([sys.executable,'flexeigen.py','example.json'],check=True,capture_output=True)
        self.assertEqual(p.stdout,(P/'EXAMPLE-RESULT.json').read_bytes())
        self.assertEqual(json.loads(p.stdout)['input_sha256'],hashlib.sha256((P/'example.json').read_bytes()).hexdigest())
        p=subprocess.run([sys.executable,'flexeigen.py','not-here.json'],capture_output=True)
        self.assertEqual(p.returncode,2)
        self.assertFalse(p.stdout)
