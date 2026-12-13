from datetime import date, timedelta
from decimal import Decimal as D
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest
from roofreserve import Config, load, simulate

ROOT = Path(__file__).parent

def config(timing="before", area="75", efficiency=".8", capacity="400", reserve="50", initial="50", flush="10"):
    return Config(*map(D, (area, efficiency, capacity, reserve, initial, flush)), timing)

def days(*rows):
    return [(date(2026, 1, 1) + timedelta(days=i), D(r), D(d))
            for i, (r, d) in enumerate(rows)]

class Tests(unittest.TestCase):
    def test_one_mm(self):
        out = simulate(days(("1", "0")), config(efficiency="1", flush="0"))
        self.assertEqual(out["totals"]["captured_l"], D("75"))

    def test_overflow_with_reserve(self):
        out = simulate(days(("10", "500")), config())
        self.assertEqual(out["totals"]["overflow_l"], D("240"))
        self.assertEqual(out["totals"]["served_l"], D("350"))
        self.assertEqual(out["end_l"], D("50"))

    def test_limited_flush(self):
        out = simulate(days((".1", "0")), config())
        self.assertEqual(out["totals"]["diverted_l"], D("6"))
        self.assertEqual(out["totals"]["captured_l"], 0)

    def test_timing(self):
        profile = days(("10", "100"), ("0", "100"))
        a = simulate(profile, config())
        b = simulate(profile, config(timing="after"))
        self.assertEqual(a["totals"]["unmet_l"], 0)
        self.assertEqual(b["totals"]["unmet_l"], 100)

    def test_shortage_streak(self):
        out = simulate(days(("0","100"), ("0","100"), ("10","100"), ("0","0"), ("0","500")), config())
        self.assertEqual((out["days_with_shortfall"],out["longest_shortfall_run_days"]), (3,2))

    def test_empty_or_bad_config(self):
        for profile, cfg in [((), config()), (days(("0","0")), config(initial="20")),
                             (days(("0","0")), config(efficiency="1.001"))]:
            with self.assertRaises(ValueError):
                simulate(profile, cfg)

    def test_duplicate_gap_invalid_and_no_file_data(self):
        for tail in ("2026-05-01,0,1", "2026-05-03,0,1", "2026-5-02,0,1", "2026-05-02,nan,1",
                     "2026-05-02,0", "2026-05-02,0,1e3", "2026-05-02,-1,2"):
            with tempfile.TemporaryDirectory() as td:
                p = Path(td) / "input.csv"
                p.write_text("date,precip_mm,demand_l\n2026-05-01,0,1\n" + tail + "\n")
                with self.assertRaises(ValueError):
                    list(load(p))

    def test_conservation_and_reserve_in_two_policies(self):
        r = random.Random(63)
        profile = days(*((str(r.randint(0, 70)), str(r.randint(0, 300))) for _ in range(1500)))
        for timing in ("before", "after"):
            out = simulate(profile, config(timing))
            self.assertEqual(out["balance_residual_l"], 0)
            self.assertTrue(all(50 <= row["end_l"] <= 400 for row in out["daily"]))
            self.assertEqual(out["totals"]["demand_l"], out["totals"]["served_l"]+out["totals"]["unmet_l"])

    def test_cli_reference(self):
        p = subprocess.run([sys.executable,"roofreserve.py","example-week.csv","--area","75",
                            "--capacity","400","--reserve","50","--flush","10","--summary"],
                           cwd=ROOT, capture_output=True, text=True, check=True, timeout=5)
        self.assertEqual(json.loads(p.stdout),json.loads((ROOT/"EXAMPLE-RESULT.json").read_text()))

    def test_cli_failed_input(self):
        p = subprocess.run([sys.executable,"roofreserve.py","example-week.csv","--area","75","--capacity","-1"],
                           cwd=ROOT, capture_output=True, text=True, timeout=5)
        self.assertEqual(p.returncode, 2)
        self.assertEqual(p.stdout, "")
