# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import json,math,subprocess,sys,unittest
from pathlib import Path
import tether as t
R=Path(__file__).resolve().parent
ALT=(t.GEO-t.R0)/1000
def sim(rho=1790,scale=7.0,factor=2,alt=ALT,cap=1000,samples=9,rotate=True):
    return t.estimate(rho,scale,factor,alt,cap,samples,rotate)

class TetherTests(unittest.TestCase):
    def test_geo(self):
        self.assertAlmostEqual(t.GEO/1000,42164.17,places=1)
        self.assertAlmostEqual(t.gravity(t.GEO),0,places=12)
    def test_surface_gravity(self):
        self.assertAlmostEqual(t.gravity(t.R0),9.764,places=2)
    def test_independent_quadrature(self):
        for omega in (t.OMEGA,0):
            a,b=t.R0,t.GEO
            self.assertTrue(math.isclose(t.potential(a,b,omega),t.numerical_potential(a,b,omega),rel_tol=1e-11))
    def test_no_rotation_closed_form(self):
        r=sim(rotate=False)
        self.assertAlmostEqual(r["integrated_effective_acceleration_J_per_kg"],t.MU*(1/t.R0-1/t.GEO),places=6)
        self.assertGreater(r["area_ratio"],sim()["area_ratio"])
    def test_toray_preset(self):
        self.assertAlmostEqual(sim()["log10_area_ratio"],10.755187214531613,places=10)
        self.assertFalse(sim()["passes_taper_limit"])
    def test_zylon_preset(self):
        self.assertAlmostEqual(sim(rho=1560,scale=5.8)["log10_area_ratio"],11.312525947089695,places=10)
    def test_required_strength(self):
        r=sim()
        candidate=sim(scale=r["required_nominal_gpa_for_taper_limit"])
        self.assertAlmostEqual(candidate["log10_area_ratio"],3,places=11)
    def test_factors(self):
        self.assertAlmostEqual(sim(factor=4)["log10_area_ratio"],2*sim(factor=2)["log10_area_ratio"])
        self.assertAlmostEqual(sim(factor=1)["log10_area_ratio"],.5*sim(factor=2)["log10_area_ratio"])
    def test_monotonic_profile(self):
        profile=sim(samples=31)["profile"]
        self.assertEqual(profile[0]["log10_area_ratio"],0)
        self.assertTrue(all(a["log10_area_ratio"]<b["log10_area_ratio"] for a,b in zip(profile,profile[1:])))
    def test_log_space_handles_overflow(self):
        z=sim(rho=30000,scale=.001)
        self.assertIsNone(z["area_ratio"])
        self.assertGreater(z["log10_area_ratio"],308)
    def test_rejects_bounds(self):
        for kw in ({"alt":ALT+1},{"samples":True},{"cap":1},{"rho":float("nan")},{"factor":.9}):
            with self.subTest(kw=kw),self.assertRaises(ValueError): sim(**kw)
    def test_examples_and_cli_error(self):
        for flags,name in (([],"example-result.json"),(["--no-rotation"],"example-nonrotating.json")):
            p=subprocess.run([sys.executable,str(R/"tether.py"),*flags],check=True,capture_output=True,text=True)
            result=json.loads(p.stdout)
            prior=json.loads((R/name).read_text())
            self.assertEqual([x["material"] for x in result["results"]],[x["material"] for x in prior["results"]])
            for row,ref in zip(result["results"],prior["results"]):
                self.assertTrue(math.isclose(row["area_ratio"],ref["area_ratio"],rel_tol=1e-12))
        p=subprocess.run([sys.executable,str(R/"tether.py"),"--density","1790"],capture_output=True,text=True)
        self.assertEqual((p.returncode,p.stdout),(2,""))
        self.assertIn("Adam Joseph Rivers",p.stderr)
