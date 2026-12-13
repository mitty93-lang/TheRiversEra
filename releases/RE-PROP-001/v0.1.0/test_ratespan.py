import json,math,subprocess,sys,unittest
from pathlib import Path
from statistics import NormalDist
from ratespan import cdf,exact,plan,wilson

ROOT=Path(__file__).resolve().parent

class RateSpanTest(unittest.TestCase):
    def test_nist_exact_example_with_reported_precision(self):
        lo,hi=exact(4,20,.90)
        self.assertLess(abs(lo-.071354),1e-6)
        self.assertLess(abs(hi-.401029),1e-6)

    def test_independent_binomial_cdf_at_endpoints(self):
        for k,n,conf in ((4,20,.9),(12,20,.95),(1,9,.8),(55,80,.99)):
            lo,hi=exact(k,n,conf)
            alpha=(1-conf)/2
            def direct(m,p):
                return sum(math.comb(n,i)*p**i*(1-p)**(n-i) for i in range(m+1))
            self.assertAlmostEqual(direct(k-1,lo),1-alpha,places=12)
            self.assertAlmostEqual(direct(k,hi),alpha,places=12)

    def test_twenty_trial_wilson_rounding(self):
        a,b=wilson(2,20,.95),wilson(17,20,.95)
        self.assertEqual([round(v,2) for v in a],[.03,.30])
        self.assertEqual([round(v,2) for v in b],[.64,.95])

    def test_wilson_score_inversion(self):
        k,n=4,20
        lo,hi=wilson(k,n,.9)
        z=NormalDist().inv_cdf(.95)
        self.assertAlmostEqual((k/n-lo)/math.sqrt(lo*(1-lo)/n),z)
        self.assertAlmostEqual((hi-k/n)/math.sqrt(hi*(1-hi)/n),z)

    def test_zero_and_all_success(self):
        n=15
        a=exact(0,n,.95); b=exact(n,n,.95)
        self.assertEqual((a[0],b[1]),(0,1))
        self.assertAlmostEqual(a[1],1-.025**(1/n))
        self.assertAlmostEqual(b[0],.025**(1/n))
        self.assertEqual((wilson(0,n,.95)[0],wilson(n,n,.95)[1]),(0,1))

    def test_validation_invalid_and_precise_types(self):
        for k,n,c in ((7,4,.95),(-1,4,.95),(True,4,.95),(2,0,.95),(2,4,float("nan"))):
            with self.assertRaises(ValueError):
                wilson(k,n,c)
        with self.assertRaises(ValueError):
            exact(2,10001,.95)

    def test_plan_conservative_minimal(self):
        r=plan(.10,.95); n=r['trials']
        self.assertEqual(n,381)
        z=NormalDist().inv_cdf(.975)
        self.assertGreater(z/math.sqrt(n-1+z*z),.10)
        for k in range(n+1):
            lo,hi=wilson(k,n,.95)
            self.assertLessEqual(hi-lo,.10)

    def test_exact_cdf_tail_symmetry(self):
        self.assertAlmostEqual(cdf(69,70,1e-20),1)
        self.assertAlmostEqual(cdf(3,23,.2)+cdf(19,23,.8),1)

    def test_cli_nist_through_real_entry_point(self):
        p=subprocess.run([sys.executable,ROOT/'ratespan.py','interval','4','20','--confidence','.90'],
                         capture_output=True,text=True,check=True)
        r=json.loads(p.stdout)
        self.assertAlmostEqual(r['two_sided_intervals']['exact']['upper'],.40102811733)

    def test_cli_rejects_impossible_trial_count(self):
        p=subprocess.run([sys.executable,ROOT/'ratespan.py','plan','1e-10'],capture_output=True,text=True)
        self.assertEqual(p.returncode,2)
        self.assertEqual(p.stdout,'')
