import csv
from decimal import Decimal
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from driftgate import ATTR,fit_segment,parse
from make_fixtures import generate

ROOT=Path(__file__).resolve().parent
SAMPLE=ROOT/"fixtures/calibration.csv"
CMD=[sys.executable,str(ROOT/"driftgate.py")]

class DriftTests(unittest.TestCase):
    def setUp(self):
        self.groups,_=parse(SAMPLE)

    def fit(self, key):
        return fit_segment(self.groups[key],.0001,1000,.25)

    def test_robust_known_positive_drift(self):
        r=self.fit("calibrated")
        self.assertAlmostEqual(r["offset_at_origin_seconds"],.008,delta=.00003)
        self.assertAlmostEqual(r["drift_ppm"],23,delta=.1)
        self.assertEqual((r["status"],r["inliers"]),("qualified",35))
        self.assertLess(r["inlier_rms_seconds"],.000025)
        self.assertEqual({x["id"] for x in r["residuals"] if not x["pilot_inlier"]},
                         {"obs-04","obs-11","obs-25","obs-32","obs-36"})

    def test_negative_drift_independent_segment(self):
        r=self.fit("fast-clock")
        self.assertAlmostEqual(r["drift_ppm"],-140,delta=.1)
        self.assertEqual(r["inliers"],38)

    def test_threshold(self):
        self.assertIn("drift_magnitude_exceeded",self.fit("beyond-policy")["reasons"])
        r=fit_segment(self.groups["calibrated"],.0001,1000,.01)
        self.assertIn("outlier_fraction_exceeded",r["reasons"])

    def test_epochs_and_precision(self):
        y=[(Decimal("1700000000.000000001")+i,str(i),
            Decimal("1700000000.000000002")+i,0) for i in range(5)]
        r=fit_segment(y,1e-12,10,.1)
        self.assertEqual(r["local_origin_seconds"],"1700000000.000000001")
        self.assertAlmostEqual(r["offset_at_origin_seconds"],1e-9,places=16)

    def test_duplicates_require_review(self):
        data=self.groups["calibrated"][:5]
        data.append((data[-1][0],"fresh",data[-1][2],0))
        self.assertEqual(fit_segment(data,.0001,1000,.25)["reasons"],
                         ["nonincreasing_or_unresolved_local_timestamps"])

    def test_practical_10000_cycle_limit_case(self):
        x=[(Decimal(k),f"k{k}",Decimal(k)+Decimal(".002"),0) for k in range(10000)]
        r=fit_segment(x,1e-6,1000,.25)
        self.assertEqual(r["inliers"],10000)
        self.assertAlmostEqual(r["offset_at_origin_seconds"],.002,places=12)
        self.assertAlmostEqual(r["drift_ppm"],0,places=10)

    def test_malformed_timestamp(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"x"; p.write_text(SAMPLE.read_text().replace("0.000025","NaN",1))
            with self.assertRaisesRegex(ValueError,"row 2"):
                parse(p)

    def test_generator_fixture_exact(self):
        with tempfile.TemporaryDirectory() as t:
            f=Path(t)/"f";generate(f)
            self.assertEqual(f.read_bytes(),SAMPLE.read_bytes())

    def test_cli_preserves_report_in_gate(self):
        a=subprocess.run(CMD+[str(SAMPLE),"--require-qualified"],capture_output=True,text=True)
        self.assertEqual(a.returncode,3)
        self.assertIn(ATTR,a.stderr)
        self.assertEqual(json.loads(a.stdout),json.loads((ROOT/"example-report.json").read_text()))

    def test_permutation_stable_model(self):
        expected=self.fit("calibrated")
        self.groups["calibrated"].reverse()
        self.assertEqual(self.fit("calibrated"),expected)
