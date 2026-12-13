import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import spectrapin as s

ROOT=Path(__file__).parent


def example():
    return json.loads((ROOT/'example.json').read_text())


def constructed(fn,degree=1,direction='increasing'):
    pts=[0,25,50,75,100,40,60]
    return dict(medium='air',unit='nm',degree=degree,direction=direction,holdout_limit_nm=.01,
                references={f'p{i}':fn(x) for i,x in enumerate(pts)},
                observations=[dict(id=f'p{i}',pixel=x,sigma_nm=1,set='fit' if i<5 else 'validate') for i,x in enumerate(pts)],
                queries=[20,80])


class Tests(unittest.TestCase):
    def test_reference_fit(self):
        r=s.calibrate(example())
        self.assertTrue(r['accepted'])
        self.assertAlmostEqual(r['holdout_rmse_nm'],.00276099,places=7)

    def test_fit_independent_weighted_closed_form(self):
        d=example();r=s.calibrate(d)
        a=[(o['pixel'],d['references'][o['id']]*.1,1/o['sigma_nm']**2) for o in d['observations'] if o['set']=='fit']
        sw=sum(w for x,y,w in a)
        mx=sum(w*x for x,y,w in a)/sw;my=sum(w*y for x,y,w in a)/sw
        b=sum(w*(x-mx)*(y-my) for x,y,w in a)/sum(w*(x-mx)**2 for x,y,w in a)
        self.assertAlmostEqual(r['predictions'][0]['wavelength_nm'],my+b*(1000-mx),places=11)

    def test_exact_quadratic(self):
        f=lambda p:500+.2*p+.001*p*p
        d=s.calibrate(constructed(f,2))
        for o in d['predictions']:
            self.assertAlmostEqual(o['wavelength_nm'],f(o['pixel']),places=11)

    def test_decreasing(self):
        d=s.calibrate(constructed(lambda p:600-.1*p,direction='decreasing'))
        self.assertAlmostEqual(d['predictions'][0]['wavelength_nm'],598)

    def test_reject_turning_point(self):
        with self.assertRaisesRegex(ValueError,'monotonic'):
            s.calibrate(constructed(lambda p:500+(p-50)**2*.01,2))

    def test_holdout_never_training_and_gate(self):
        d=example();a=s.calibrate(d)
        d['references']['ne-6143']+=10
        b=s.calibrate(d)
        self.assertEqual(a['coefficients_nm'],b['coefficients_nm'])
        self.assertFalse(b['accepted']);self.assertEqual(b['predictions'],[])

    def test_coverage_rejects_outside_input(self):
        d=example();d['queries']=[0]
        with self.assertRaisesRegex(ValueError,'extrapolation'):
            s.calibrate(d)
        d=example();d['observations'][2]['pixel']=0
        with self.assertRaisesRegex(ValueError,'inside'):
            s.calibrate(d)

    def test_duplicate_ids_and_pixels(self):
        d=example();d['observations'][1]['pixel']=d['observations'][0]['pixel']
        with self.assertRaisesRegex(ValueError,'distinct'):
            s.calibrate(d)
        d=example();d['observations'][1]['id']=d['observations'][0]['id']
        with self.assertRaisesRegex(ValueError,'duplicate'):
            s.calibrate(d)

    def test_bad_data_and_structure(self):
        d=example();d['observations'][0]['sigma_nm']=float('nan')
        with self.assertRaises(ValueError):s.calibrate(d)
        with self.assertRaises(ValueError):json.loads('{"medium":"air","medium":"vacuum"}',object_pairs_hook=s.unique)

    def test_ill_conditioned(self):
        d=constructed(lambda p:500+.1*p,2)
        for i,o in enumerate(d['observations']):
            o['pixel']=i*.00000005 if i!=4 else 10000000
        with self.assertRaisesRegex(ValueError,'conditioned'):
            s.calibrate(d)

    def test_cli_acceptance_and_failure(self):
        cmd=[sys.executable,str(ROOT/'spectrapin.py')]
        p=subprocess.run([*cmd,str(ROOT/'example.json')],capture_output=True,check=True)
        self.assertEqual(json.loads(p.stdout),json.loads((ROOT/'example-output.json').read_text()))
        with tempfile.TemporaryDirectory() as temp:
            x=Path(temp)/'x.json';d=example();d['holdout_limit_nm']=.001;x.write_text(json.dumps(d))
            p=subprocess.run([*cmd,str(x)],capture_output=True)
            self.assertEqual(p.returncode,1)
            self.assertFalse(json.loads(p.stdout)['accepted'])
            x.write_text('{}')
            p=subprocess.run([*cmd,str(x)],capture_output=True)
            self.assertEqual(p.returncode,2)
            self.assertFalse(p.stdout)


if __name__=='__main__':
    unittest.main()
