# SPDX-License-Identifier: MIT
import csv, io, json, math, subprocess, sys, unittest
from decimal import Decimal as D
from agebasis import age,process,result,scalar

def parsed(s):
    return process(csv.DictReader(io.StringIO("sample,kind,fraction_modern,sigma_fm\n"+s)))

class AgeTests(unittest.TestCase):
    def test_primary_half_life(self):
        self.assertEqual(round(age(D("0.5"))),5568)
        self.assertEqual(round(age(D("0.25"))),11136)
    def test_modern(self):
        self.assertEqual(age(D(1)),0)
        self.assertLess(age(D("1.03")),0)
    def test_independent_integral(self):
        for x in ("0.3","0.5","0.8","1.1","2"):
            # Integrate 1/u from fraction through 1, not using a log.
            a,b,n=float(x),1.,12000
            h=(b-a)/n
            total=1/a+1/b+sum((4 if k%2 else 2)/(a+k*h) for k in range(1,n))
            self.assertAlmostEqual(float(age(D(x))),8033*h*total/3,places=8)
    def test_uncertainty_asymmetric(self):
        row=result("a","estimate",D("0.5"),D("0.01"))
        a,lo,hi=[D(row[k]) for k in ("age_bp","band_young_bp","band_old_bp")]
        self.assertGreater(hi-a,a-lo)
        self.assertEqual(row["first_order_sigma_bp"],"160.660")
    def test_independent_derivative(self):
        f,h=D("0.7"),D("0.00001")
        r=result("a","estimate",f,h)
        self.assertAlmostEqual(float(r["first_order_sigma_bp"]),(float(age(f-h)-age(f+h))/2),places=3)
    def test_nonpositive_lower_band(self):
        for s in ("0.01","0.02"):
            row=result("a","estimate",D("0.01"),D(s))
            self.assertIsNone(row["band_old_bp"])
            self.assertTrue(row["band_old_open"])
    def test_assay_limit_is_not_estimate(self):
        row=parsed("a,upper_limit,0.005,\n")["rows"][0]
        self.assertIsNone(row["age_bp"])
        expected=-8033*math.log(0.005)
        lower=float(row["age_at_reported_limit_bp"])
        self.assertLessEqual(lower,expected)
        self.assertLess(expected-lower,0.001)
        self.assertEqual(row["age_relation"],"at_least_age_at_reported_limit")
    def test_zero_sigma(self):
        r=result("a","estimate",D("0.25"),D(0))
        self.assertLessEqual(D(r["band_young_bp"]),D(r["age_bp"]))
        self.assertLessEqual(D(r["age_bp"]),D(r["band_old_bp"]))
        self.assertLessEqual(D(r["band_old_bp"])-D(r["band_young_bp"]),D("0.001"))
    def test_bad_rows(self):
        for x in ("a,estimate,0,0\n","a,estimate,0.5,\n","a,estimate,1e-2,0\n","a,upper_limit,0.1,0.01\n",
                  "a,estimate,0.5,0\na,estimate,0.6,0\n","a,estimate,0.5,0,wrong\n",""):
            with self.subTest(x=x),self.assertRaises(ValueError): parsed(x)
        with self.assertRaises(ValueError): scalar("99")
    def test_cli(self):
        args=[sys.executable,"-B","agebasis.py"]
        out=json.loads(subprocess.check_output(args+["example.csv"]))
        self.assertFalse(out["calibrated_calendar_dates"])
        self.assertEqual(out["sample_count"],4)
        p=subprocess.run(args+["missing.csv"],capture_output=True)
        self.assertEqual(p.returncode,2)
        self.assertFalse(p.stdout)
