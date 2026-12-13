import json,math,subprocess,sys,tempfile,unittest
from pathlib import Path
from dewmargin import dew_c,reading,read_batch

ROOT=Path(__file__).resolve().parent

class DewMarginTest(unittest.TestCase):
    def test_noaa_reference_rounded(self):
        r=reading(90,50,69,'F',0,0,0)
        self.assertEqual(round(r['dew_point']),69)
        self.assertAlmostEqual(r['dew_point'],68.86088772476808)

    def test_independent_numeric_inverse(self):
        def vapour(t):
            return 6.112*math.exp(17.62*t/(243.12+t))
        for air,rh in ((5,99),(20,65),(25,45),(35,70),(55,40)):
            target=vapour(air)*rh/100
            lo,hi=-45,air
            for _ in range(90):
                mid=(lo+hi)*.5
                if vapour(mid)<target:lo=mid
                else:hi=mid
            self.assertAlmostEqual(dew_c(air,rh),(lo+hi)*.5,places=12)

    def test_saturation_and_fahrenheit_delta(self):
        r=reading(68,100,68,'F',0,0,0)
        self.assertAlmostEqual(r['dew_point'],68)
        self.assertAlmostEqual(r['surface_minus_dew_point'],0)
        self.assertEqual(r['relation'],'overlaps_dew_point')

    def test_assumed_tolerances_cross_threshold(self):
        r=reading(90,50,69,'F',.5,2,.5)
        self.assertLess(r['margin_interval'][0],0)
        self.assertGreater(r['margin_interval'][1],0)
        self.assertEqual(r['relation'],'overlaps_dew_point')

    def test_uncertainty_extrema_match_exhaustive_corners(self):
        b=reading(25,60,18,'C',1,4,.5)
        brute=[s-dew_c(t,r) for s in (17.5,18.5) for t in (24,26) for r in (56,64)]
        self.assertAlmostEqual(b['margin_interval'][0],min(brute))
        self.assertAlmostEqual(b['margin_interval'][1],max(brute))

    def test_both_unambiguous_classes(self):
        self.assertEqual(reading(20,60,5,'C',.1,1,.1)['relation'],'below_dew_point')
        self.assertEqual(reading(20,60,20,'C',.1,1,.1)['relation'],'above_dew_point')

    def test_subzero_surface_is_flagged_as_phase_note(self):
        r=reading(10,70,-.5,'C',0,0,.5)
        self.assertEqual(r['phase_note'],'below_freezing_surface_in_range')

    def test_invalid_and_out_of_domain(self):
        for row in ((20,0,20,'C',0,0,0),(float('nan'),20,20,'C',0,0,0),
                    (20,1,20,'C',0,1,0),(-45,1,0,'C',0,0,0)):
            with self.assertRaises(ValueError):
                reading(*row)

    def test_duplicate_input_ids_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            file=Path(d)/'input.csv'
            file.write_text('id,air_temperature,relative_humidity_pct,surface_temperature\nx,20,50,5\nx,20,50,5\n')
            with self.assertRaisesRegex(ValueError,'duplicate'):
                read_batch(file)

    def test_cli_batch_matches_expected_groups(self):
        p=subprocess.run([sys.executable,ROOT/'dewmargin.py','batch',ROOT/'surface-example.csv',
                          '--unit','F','--air-tol','.5','--rh-tol','2','--surface-tol','.5'],
                         capture_output=True,text=True,check=True)
        self.assertEqual(json.loads(p.stdout)['counts'],{
            'above_dew_point':1,'below_dew_point':1,'overlaps_dew_point':1})
