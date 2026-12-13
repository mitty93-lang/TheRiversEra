# SPDX-License-Identifier: MIT
import csv,io,itertools,json,math,subprocess,sys,unittest
from crestspan import G,solve,table

class WaveTests(unittest.TestCase):
    def test_noaa_deep_wavelength_and_group(self):
        r=solve(10,1000)
        self.assertAlmostEqual(r["wavelength_m"],156,delta=.2)
        self.assertAlmostEqual(r["phase_speed_m_s"],15.6,delta=.02)
        self.assertAlmostEqual(r["group_to_phase"],.5,places=12)
    def test_shallow_analytic_limit(self):
        r=solve(120,.05)
        self.assertAlmostEqual(r["phase_speed_m_s"],math.sqrt(G*.05),places=5)
        self.assertAlmostEqual(r["group_to_phase"],1,places=5)
    def test_known_kh_inverse_grid(self):
        for x,h in itertools.product((.1,.5,1,2,8),(5.,10.,20.,30.)):
            period=2*math.pi/math.sqrt(G*(x/h)*math.tanh(x))
            r=solve(period,h)
            self.assertAlmostEqual(r["wavenumber_rad_m"],x/h,places=13)
            self.assertAlmostEqual(r["wavelength_m"],2*math.pi*h/x,places=9)
    def test_independent_group_derivative(self):
        for t,h in itertools.product((3,8,20,120),(.5,4,20,200)):
            r=solve(t,h)
            k=r["wavenumber_rad_m"]; dk=k/100000
            def f(x): return math.sqrt(G*x*math.tanh(x*h))
            self.assertAlmostEqual(r["group_speed_m_s"],(f(k+dk)-f(k-dk))/(2*dk),delta=1e-7)
    def test_residual_and_speed_bounds(self):
        for t,h in itertools.product((1,2,10,60,120),(.05,.5,5,50,500,10000)):
            r=solve(t,h)
            self.assertLess(r["relative_dispersion_residual"],1e-13)
            self.assertTrue(.5<=r["group_to_phase"]<=1.)
            self.assertLessEqual(r["wavelength_m"],min(r["shallow_limit_wavelength_m"],r["deep_limit_wavelength_m"])*(1+1e-14))
    def test_wavelength_increases_at_fixed_period(self):
        x=[solve(10,h)["wavelength_m"] for h in (.1,1,10,100,1000)]
        self.assertEqual(x,sorted(x))
    def test_invalid_values(self):
        for t,h in ((0,1),(10,0),(121,1),(10,10001),(float("nan"),1),(2,float("inf"))):
            with self.assertRaises(ValueError): solve(t,h)
    def test_schema_and_duplicate(self):
        for s in ("bad,wrong,value\n","case,period_s,depth_m\n",
                  "case,period_s,depth_m\nx,10,20\nx,10,30\n"):
            with self.assertRaises(ValueError): table(csv.DictReader(io.StringIO(s)))
    def test_phase_identity(self):
        for t,h in [(1,.05),(10,2),(120,10)]:
            r=solve(t,h)
            self.assertAlmostEqual(r["phase_speed_m_s"]*t,r["wavelength_m"],places=11)
    def test_cli(self):
        p=[sys.executable,"-B","crestspan.py"]
        r=json.loads(subprocess.check_output(p+["example.csv"]))
        x=[float(z["wavelength_m"]) for z in r["cases"]]
        self.assertEqual(x,sorted(x,reverse=True))
        bad=subprocess.run(p+["missing.csv"],capture_output=True)
        self.assertEqual(bad.returncode,2)
        self.assertFalse(bad.stdout)
