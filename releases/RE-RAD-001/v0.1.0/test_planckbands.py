# SPDX-License-Identifier: MIT
import csv,io,json,math,subprocess,sys,unittest
from planckbands import C2,NORM,SIGMA,WIEN,model,quadrature,table

def tail_series(x):
    # Integral x..infinity of x^3*sum_{n>=1} exp(-n*x): analytic term-by-term.
    return math.fsum(math.exp(-n*x)*(x**3/n+3*x*x/n**2+6*x/n**3+6/n**4) for n in range(1,801))

class PlanckTests(unittest.TestCase):
    def test_nist_wien_constant(self):
        self.assertAlmostEqual(WIEN,2.897771955e-3,places=12)
    def test_nist_stefan_constant(self):
        self.assertAlmostEqual(SIGMA,5.670374419e-8,delta=1e-17)
    def test_complete_integral(self):
        self.assertAlmostEqual(quadrature(0,80),math.pi**4/15,places=12)
    def test_series_reference(self):
        for a,b in ((.05,.5),(.1,1),(.5,4),(1,5),(3,15),(5,15),(10,80)):
            self.assertAlmostEqual(quadrature(a,b),tail_series(a)-tail_series(b),places=12)
    def test_nasa_solar_temperature_peak(self):
        x=model(5800,.4,.7)
        self.assertAlmostEqual(x["wavelength_peak_um"],.4996,places=4)
        a=C2/(5800*.7e-6); b=C2/(5800*.4e-6)
        self.assertAlmostEqual(x["fraction_of_radiant_power"],(tail_series(a)-tail_series(b))/NORM,places=12)
    def test_adjacent_bands_sum(self):
        y=lambda a,b:model(4200,a,b)["fraction_of_radiant_power"]
        self.assertAlmostEqual(y(.1,1.3),y(.1,.6)+y(.6,1.3),places=12)
    def test_scaling_and_flux_identity(self):
        a,b=model(4000,.4,1),model(8000,.2,.5)
        self.assertAlmostEqual(a["fraction_of_radiant_power"],b["fraction_of_radiant_power"],places=14)
        self.assertAlmostEqual(b["ideal_surface_band_W_m2"]/a["ideal_surface_band_W_m2"],16,places=11)
    def test_truncated_tail_is_tiny(self):
        self.assertLess(tail_series(80)/NORM,2e-30)
        self.assertEqual(model(1000,.001,.01)["fraction_of_radiant_power"],0.)
    def test_bad_cases(self):
        for t,a,b in [(999,.4,1),(100001,.4,1),(5800,.7,.4),(5800,0,.7),(float("nan"),.4,.7)]:
            with self.assertRaises(ValueError): model(t,a,b)
        for s in ("case,temperature_K,low_um,high_um\n","case,temperature_K,low_um,high_um\nx,5800,.4,.7\nx,5800,.4,.7\n"):
            with self.assertRaises(ValueError): table(csv.DictReader(io.StringIO(s)))
    def test_cli(self):
        p=[sys.executable,"-B","planckbands.py"]
        r=json.loads(subprocess.check_output(p+["example.csv"]))
        self.assertEqual(len(r["cases"]),3)
        self.assertGreater(float(r["cases"][0]["fraction_of_radiant_power"]),.3)
        err=subprocess.run(p+["missing.csv"],capture_output=True)
        self.assertEqual(err.returncode,2)
        self.assertFalse(err.stdout)
