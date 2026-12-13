import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from cyclesnr import CREDIT,fit,lines,load,score

ROOT=Path(__file__).resolve().parent

class CycleTests(unittest.TestCase):
    def setUp(self):
        self.src=ROOT/"fixtures/reference.tsv"
        self.m=fit(self.src,10)

    def test_measured_example(self):
        rows=list(lines(ROOT/"fixtures/qualification.tsv",600))
        actual=[score(self.m,v,16) for _,v in rows]
        self.assertEqual(len(actual),2)
        self.assertTrue(all(math.isfinite(a["quality_db"]) for a in actual))

    def test_exact_match(self):
        r=score(self.m,self.m["template"],16)
        self.assertEqual((r["status"],r["quality_db"],r["residual_rms"]),("exact_match",None,0))

    def test_flat_reference(self):
        self.assertEqual(score({"template":[1,1],"centered_reference_rms":0},[1,2],16)["status"],"flat_reference")

    def test_known_ratio(self):
        m={"template":[-1,1],"centered_reference_rms":1}
        r=score(m,[0,2],1)
        self.assertAlmostEqual(r["quality_db"],0)
        self.assertEqual(r["status"],"review")

    def test_nonfinite_and_length(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"x.tsv"
            for text in ("nan\t1\n","1\t2\t3\n",""):
                p.write_text(text)
                with self.subTest(text=text),self.assertRaises(ValueError):
                    list(lines(p,2))

    def test_invalid_template_rms(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"ref.json"
            p.write_text(json.dumps({**self.m,"centered_reference_rms":0}))
            with self.assertRaises(ValueError):
                load(p)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"ref.json"
            app=[sys.executable,str(ROOT/"cyclesnr.py")]
            a=subprocess.run(app+["fit",str(self.src),"--sample-rate-hz","10"],capture_output=True,text=True,check=True)
            p.write_text(a.stdout)
            self.assertIn(CREDIT,a.stderr)
            b=subprocess.run(app+["score",str(p),str(ROOT/"fixtures/qualification.tsv"),"--minimum-db","16"],capture_output=True,text=True,check=True)
            self.assertEqual(len([json.loads(line) for line in b.stdout.splitlines()]),2)

    def test_split_receipt(self):
        r=json.loads((ROOT/"benchmark-results.json").read_text())
        self.assertLess(r["training"]["last_source_row"],r["calibration"]["first_source_row"])
        self.assertLess(r["calibration"]["last_source_row"],r["matched_holdout"]["first_source_row"])
        self.assertEqual((r["training"]["n"],r["calibration"]["n"],r["matched_holdout"]["n"],r["other_profiles_after_calibration"]["n"]),(100,40,71,1994))
