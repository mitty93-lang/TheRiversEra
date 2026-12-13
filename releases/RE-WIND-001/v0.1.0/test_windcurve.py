import json,math,subprocess,sys,unittest
from pathlib import Path
from windcurve import Curve,analyze
ROOT=Path(__file__).resolve().parent

def fixture():
    return json.loads((ROOT/'reference-weibull.json').read_text())

class WindCurveTest(unittest.TestCase):
    def test_cut_in_cutout_and_rated(self):
        c=Curve(fixture()['power_curve'])
        self.assertEqual([c.at(v) for v in (2.9,3,11.4,24.99,25,26)],[0,0,5000,5000,0,0])

    def test_segment_interpolation(self):
        c=Curve([[1,0],[5,4],[8,4]])
        self.assertEqual(c.at(3),2)

    def test_exact_exponential_benchmark(self):
        # Integral of v*exp(-v) over [0,1] plus exp(-v) over [1,2].
        c=Curve([[0,0],[1,1],[2,1]])
        pred,low,high=c.expectations(1,1,512)
        exact=1-math.exp(-1)-math.exp(-2)
        self.assertAlmostEqual(pred,exact,places=6)
        self.assertEqual(low,0)
        self.assertAlmostEqual(high,math.exp(-2))

    def test_partial_duration_is_not_extrapolated(self):
        d=json.loads((ROOT/'short-duration.json').read_text())
        r=analyze(d)
        self.assertEqual(r['represented_hours'],23)
        self.assertEqual(r['missing_hours'],1)
        self.assertEqual(r['gross_kwh'],55200)
        self.assertAlmostEqual(r['net_kwh'],48244.8)

    def test_zero_availability(self):
        d=fixture()
        d['availability']=0
        result=analyze(d)
        self.assertEqual(result['net_kwh'],0)
        self.assertGreater(result['gross_kwh'],0)

    def test_invalid_curve_and_resource(self):
        for points in ([[3,1],[3,2]], [[3,0],[5,0]], [[True,0],[4,5]],[[3,0],[5,float('nan')]]):
            with self.assertRaises(ValueError):
                Curve(points)
        d=fixture()
        d['resource']['shape']=0
        with self.assertRaises(ValueError):
            analyze(d)

    def test_duration_cannot_exceed_period(self):
        d=fixture()
        d['resource']={'mode':'duration','speed_hours':[[5,5000],[6,5000]]}
        with self.assertRaises(ValueError):
            analyze(d)

    def test_refined_example_is_stable(self):
        r=analyze(fixture())
        self.assertLess(abs(r['refinement']['difference_kwh']),40)
        self.assertGreater(r['gross_kwh'],r['net_kwh'])
        self.assertLess(r['measured_or_modelled_capacity_factor'],1)

    def test_cli_fixture(self):
        run=subprocess.run([sys.executable,ROOT/'windcurve.py',ROOT/'reference-weibull.json'],
                           check=True,text=True,capture_output=True)
        report=json.loads(run.stdout)
        self.assertEqual(report['mode'],'weibull')
        self.assertAlmostEqual(report['gross_kwh'],analyze(fixture())['gross_kwh'])

    def test_input_does_not_admit_unphysical_loss(self):
        d=fixture();d['other_loss']=1.1
        with self.assertRaises(ValueError):
            analyze(d)
