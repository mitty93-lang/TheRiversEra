# SPDX-License-Identifier: MIT
import itertools,json,subprocess,sys
import unittest
from decimal import Decimal as D, ROUND_HALF_UP, localcontext
from fractions import Fraction as F
from pathlib import Path
from benchdatum import audit,inspect,normalize,number,rendered

def obs(l="100.00115",t="21",a="11.5",dl="0",dt="0",da="0"):
    return {"length_mm":[l,dl],"temperature_c":[t,dt],"cte_um_per_m_c":[a,da]}

class BenchTests(unittest.TestCase):
    def test_nist_p30_steel(self):
        self.assertEqual(inspect(obs(),F(20))[0],100)
        self.assertEqual(F("100.00115")-100,F("0.00115"))
    def test_nist_faq_23(self):
        self.assertEqual(inspect(obs(l="100.00345",t="23"),F(20))[0],100)
        self.assertEqual(((D("100.00345")-100)*1000).quantize(D("0.1"),rounding=ROUND_HALF_UP),D("3.5"))
    def test_nist_p32_comparison(self):
        r=audit({"reference_c":"20","specimen":obs(l="100.012",t="25",a="24"),
                 "master":obs(l="100.00575",t="25")})
        self.assertEqual(r["specimen_minus_master_um"]["nominal"],"0.000000000")
        self.assertEqual((D("100.012")-D("100.00575"))*1000,D("6.25"))
    def test_below_reference(self):
        self.assertEqual(inspect(obs(l="99.9977",t="18"),F(20))[0],100)
    def test_negative_and_zero_cte(self):
        self.assertEqual(inspect(obs(l="99.996",t="24",a="-10"),F(20))[0],100)
        self.assertEqual(inspect(obs(l="100",a="0"),F(20))[0],100)
    def test_independent_dense_grid(self):
        spec=obs(l="150",t="19",a="5",dl="0.01",dt="3",da="10")
        _,lo,hi=inspect(spec,F(20))
        with localcontext() as c:
            c.prec=45
            samples=[F(l/(1+a*(t-20)/10**6)) for l,t,a in itertools.product(
                map(D,["149.99","150","150.01"]),map(D,["16","17","18","19","20","21","22"]),
                map(D,["-5","0","5","10","15"]))]
        self.assertLess(abs(lo-min(samples)),F(1,10**39))
        self.assertLess(abs(hi-max(samples)),F(1,10**39))
    def test_outward_rounding(self):
        self.assertEqual(rendered(F(0),F(-1,3),F(1,3)),{"nominal":"0.000000000","low":"-0.333333334","high":"0.333333334"})
    def test_comparison_categories(self):
        b={"reference_c":"20","specimen":obs(l="100",t="20",dl="0.001"),"master":obs(l="100",t="20")}
        self.assertEqual(audit(dict(b,comparison_tolerance_um="1"))["comparison"],"within")
        self.assertEqual(audit(dict(b,comparison_tolerance_um="0.5"))["comparison"],"overlap")
        b["master"]=obs(l="100.005",t="20")
        self.assertEqual(audit(dict(b,comparison_tolerance_um="1"))["comparison"],"outside")
    def test_bad_input(self):
        for raw in (obs(t="45"),obs(l="0"),obs(a="120"),obs(dl="-1"),obs(t="NaN")):
            with self.assertRaises(ValueError): inspect(raw,F(20))
        for raw in ("1e2","NaN","1.1234567890",25):
            with self.assertRaises(ValueError): number(raw)
    def test_cli(self):
        p=subprocess.run([sys.executable,"-B","benchdatum.py","example.json"],capture_output=True,check=True)
        r=json.loads(p.stdout)
        self.assertEqual(r["specimen_at_reference_mm"]["nominal"],"100.000000000")
        self.assertEqual(r["comparison"],"overlap")
        p=subprocess.run([sys.executable,"-B","benchdatum.py","missing.json"],capture_output=True)
        self.assertEqual(p.returncode,2)
        self.assertFalse(p.stdout)
