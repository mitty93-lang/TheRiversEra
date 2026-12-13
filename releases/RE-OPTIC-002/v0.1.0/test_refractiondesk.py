import csv,io,json,math,subprocess,sys,unittest
from pathlib import Path
from refractiondesk import characteristics,fractions

ROOT=Path(__file__).resolve().parent

class RefractionDeskTest(unittest.TestCase):
    def test_openstax_water_examples(self):
        self.assertAlmostEqual(characteristics(1,1.333)['brewster_deg'],53.1,places=1)
        self.assertAlmostEqual(characteristics(1.333,1)['critical_deg'],48.6,places=1)

    def test_brewster_and_parallel_reflection(self):
        b=characteristics(1,1.333)['brewster_deg']
        r=fractions(1,1.333,b)
        self.assertLess(r['reflectance_p'],1e-29)
        self.assertAlmostEqual(r['transmittance_p'],1.0)
        self.assertAlmostEqual(r['refraction_deg']+b,90)

    def test_critical_inclusive_and_total_internal_beyond(self):
        c=characteristics(1.333,1)['critical_deg']
        self.assertEqual(fractions(1.333,1,c)['state'],'critical')
        self.assertEqual(fractions(1.333,1,c-1e-6)['state'],'transmitting')
        m=fractions(1.333,1,c+1e-6)
        self.assertEqual(m['state'],'total_internal_reflection')
        self.assertIsNone(m['refraction_deg'])
        self.assertEqual(m['transmittance_unpolarized'],0)

    def test_normal_incidence_closed_form(self):
        p=fractions(1,1.5,0)
        self.assertAlmostEqual(p['reflectance_s'],.04)
        self.assertAlmostEqual(p['reflectance_p'],.04)
        self.assertAlmostEqual(p['transmittance_unpolarized'],.96)

    def test_independent_trigonometric_amplitudes(self):
        for n,m in [(1,1.5),(1.5,1),(1.333,1.52)]:
            for ang in (10,20,30,40):
                r=fractions(n,m,ang)
                if r['refraction_deg'] is None:
                    continue
                a,b=map(math.radians,(ang,r['refraction_deg']))
                rs=(math.sin(a-b)/math.sin(a+b))**2
                rp=(math.tan(a-b)/math.tan(a+b))**2
                self.assertAlmostEqual(r['reflectance_s'],rs,places=13)
                self.assertAlmostEqual(r['reflectance_p'],rp,places=13)

    def test_lossless_flux_and_reciprocity(self):
        for angle in range(89):
            f=fractions(1,1.333,angle)
            r=fractions(1.333,1,f['refraction_deg'])
            for p in ('s','p'):
                self.assertAlmostEqual(f['reflectance_'+p]+f['transmittance_'+p],1)
                self.assertAlmostEqual(f['reflectance_'+p],r['reflectance_'+p])

    def test_equal_index_at_steep_angle(self):
        r=fractions(1.5,1.5,89.999)
        self.assertEqual(r['reflectance_unpolarized'],0)
        self.assertEqual(r['transmittance_unpolarized'],1)
        self.assertEqual(r['refraction_deg'],89.999)

    def test_invalid_angles_or_indices(self):
        for a,b,t in ((0,1,20),(1,math.nan,20),(1,1,90),(1,1,-1),(1,1,math.inf)):
            with self.assertRaises(ValueError):
                fractions(a,b,t)

    def test_cli_sweep_and_bounds_are_exact(self):
        cmd=[sys.executable,ROOT/'refractiondesk.py','sweep','1','1.333','0','60','10','--csv']
        p=subprocess.run(cmd,capture_output=True,text=True,check=True)
        r=list(csv.DictReader(io.StringIO(p.stdout)))
        self.assertEqual(len(r),7)
        self.assertEqual(float(r[-1]['incidence_deg']),60)
        p=subprocess.run([sys.executable,ROOT/'refractiondesk.py','sweep','1','1.333','0','60','0.0000001'],
                         capture_output=True,text=True)
        self.assertEqual(p.returncode,2)

    def test_cli_published_reference_values(self):
        p=subprocess.run([sys.executable,ROOT/'refractiondesk.py','angles','1.333','1'],
                         capture_output=True,text=True,check=True)
        self.assertEqual(round(json.loads(p.stdout)['critical_deg'],1),48.6)
