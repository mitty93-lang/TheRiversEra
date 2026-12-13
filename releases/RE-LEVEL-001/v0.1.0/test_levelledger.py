# SPDX-License-Identifier: MIT
import csv,io,json,math,subprocess,sys,unittest
from decimal import Decimal as D
from fractions import Fraction as F
from levelledger import chain,run,sq_tolerance

def formatted(s):
    return chain(csv.DictReader(io.StringIO("from,to,backsight_m,foresight_m,distance_m\n"+s)))
def l(s="A,B,2.2,1.4,600\nB,C,0.903,1.2,1000\n"):
    return formatted(s)

class LevelTests(unittest.TestCase):
    def test_ngs_manual_worked_tolerance(self):
        r=run(l(),F(100),F("100.5"),"distance",F(3))
        self.assertAlmostEqual(float(r["tolerance_mm"]),3.794733192,places=8)
        self.assertEqual(round(float(r["tolerance_mm"]),2),3.79)
        self.assertEqual(r["observed_minus_known_mm"],"3.000000000")
        self.assertTrue(r["within_closure_tolerance"])
    def test_usgs_gage_limit_and_cap(self):
        for n in (1,2,4,24,25,26,100):
            s=sq_tolerance("usgs-gage",n,F(1000),None)
            self.assertAlmostEqual(math.sqrt(float(s)),min(0.003*math.sqrt(n),0.015)*0.3048,places=13)
    def test_independent_weighted_constraints(self):
        r=run(l(),F(100),F("100.5"),"distance",F(3),True)
        rows=r["setups_detail"]
        c=[D(x["distance_weighted_correction_mm"]) for x in rows]
        self.assertEqual(c,[D("-1.125"),D("-1.875")])
        self.assertEqual(sum(c),D(-3))
        self.assertEqual(c[0]/600,c[1]/1000)
        self.assertEqual(rows[-1]["balanced_elevation_m"],"100.500000000")
    def test_failed_closure_not_adjusted(self):
        r=run(l(),F(100),F("100.51"),"distance",F(3),True)
        self.assertFalse(r["balance_applied"])
        self.assertFalse(r["within_closure_tolerance"])
        self.assertNotIn("balanced_elevation_m",r["setups_detail"][-1])
        self.assertEqual(r["observed_minus_known_mm"],"-7.000000000")
    def test_equal_boundary_exact(self):
        r=run(l("A,B,1.003,1,1000\n"),F(100),F(100),"distance",F(3))
        self.assertTrue(r["within_closure_tolerance"])
        r=run(l("A,B,1.003001,1,1000\n"),F(100),F(100),"distance",F(3))
        self.assertFalse(r["within_closure_tolerance"])
    def test_closed_circuit(self):
        a=l("A,B,1.5,1,500\nB,A,1,1.5,500\n")
        self.assertTrue(run(a,F(100),F(100),"distance",F(3))["within_closure_tolerance"])
        with self.assertRaises(ValueError): run(a,F(100),F(101),"distance",F(3))
    def test_reverse_run_sign(self):
        forward=run(l(),F(100),F("100.5"),"distance",F(3))
        reverse=run(l("C,B,1.2,0.903,1000\nB,A,1.4,2.2,600\n"),F("100.5"),F(100),"distance",F(3))
        self.assertEqual(D(forward["observed_minus_known_mm"]),-D(reverse["observed_minus_known_mm"]))
    def test_chain_rejects_bad_input(self):
        for x in ("","A,B,1,1,0\n","A,A,1,1,100\n","A,B,1,1,100\nX,C,1,1,100\n",
                  "A,B,1,1,100\nB,A,1,1,100\nA,C,1,1,100\n","A,B,1,1,100,extra\n"):
            with self.subTest(x=x),self.assertRaises(ValueError): l(x)
    def test_criterion_contract(self):
        with self.assertRaises(ValueError): run(l(),F(100),F(100),"usgs-gage",F(3))
        with self.assertRaises(ValueError): run(l(),F(100),F(100),"distance")
    def test_cli(self):
        p=[sys.executable,"-B","levelledger.py","example.csv","--start-m","100","--end-m","100.5",
           "--criterion","distance","--mm-per-sqrt-km","3","--balance"]
        r=json.loads(subprocess.check_output(p))
        self.assertTrue(r["balance_applied"])
        bad=subprocess.run(p[:-2]+["0"],capture_output=True)
        self.assertEqual(bad.returncode,2)
        self.assertFalse(bad.stdout)
