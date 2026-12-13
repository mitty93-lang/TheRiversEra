import json
import random
import subprocess
import sys
import unittest
from pathlib import Path
from homegrid import Battery, Interval, simulate

HERE = Path(__file__).parent


class HomeGridTests(unittest.TestCase):
    def battery(self, **changes):
        return Battery(**({"capacity": 10, "reserve": 2, "initial": 2, "charge_kw": 3,
                           "discharge_kw": 3, "charge_eff": .8, "discharge_eff": .9} | changes))

    def test_load_precedes_charge(self):
        r, = simulate([Interval("day", 1, 2, 3)], self.battery())["intervals"]
        self.assertEqual((r["direct_kwh"], r["charge_ac_kwh"], r["stored_end_kwh"]), (2, 1, 2.8))

    def test_capacity_and_reserve(self):
        r = simulate([Interval("sun", 10, 0, 15), Interval("night", 10, 20, 0)], self.battery())
        self.assertEqual([x["stored_end_kwh"] for x in r["intervals"]], [10, 2])
        self.assertAlmostEqual(r["totals"]["avoided_unmet_kwh"], 7.2)

    def test_ac_power_limits(self):
        r = simulate([Interval("sun", .5, 0, 15), Interval("night", .1, 20, 0)], self.battery())
        self.assertAlmostEqual(r["intervals"][0]["charge_ac_kwh"], 1.5)
        self.assertAlmostEqual(r["intervals"][1]["discharge_ac_kwh"], .3)

    def test_no_storage_matches_baseline(self):
        r = simulate([Interval("night", 1, 2, 0)], self.battery(capacity=0, reserve=0, initial=0))
        self.assertEqual(r["totals"]["unmet_kwh"], r["totals"]["baseline_unmet_kwh"])

    def test_conservation(self):
        rng = random.Random(12)
        r = simulate([Interval(str(i), rng.uniform(.01, 2), rng.random()*10, rng.random()*10)
                      for i in range(1000)], self.battery())
        self.assertLess(r["totals"]["max_abs_interval_residual_kwh"], 1e-12)
        self.assertLess(abs(r["totals"]["balance_residual_kwh"]), 1e-10)
        self.assertTrue(all(2 <= x["stored_end_kwh"] <= 10 for x in r["intervals"]))
        self.assertTrue(all(0 <= x["unmet_kwh"] <= x["baseline_unmet_kwh"] for x in r["intervals"]))

    def test_rejects_bad_inputs(self):
        model = self.battery()
        for bad in ([], [Interval("x", 0, 0, 0)], [Interval("x", 1, float("nan"), 0)],
                    [Interval("x", 1, 0, 0)]*2):
            with self.assertRaises(ValueError):
                simulate(bad, model)
        with self.assertRaises(ValueError):
            self.battery(reserve=3).validate()

    def test_documented_cli(self):
        p = subprocess.run([sys.executable, "homegrid.py", "example-day.csv", "--summary"],
                           cwd=HERE, capture_output=True, text=True, check=True, timeout=5)
        got = json.loads(p.stdout)
        self.assertAlmostEqual(got["totals"]["unmet_kwh"], 9.39148772216569)
        self.assertEqual(got, json.loads((HERE/"EXAMPLE-RESULT.json").read_text()))

    def test_cli_reports_errors(self):
        p = subprocess.run([sys.executable, "homegrid.py", "example-day.csv", "--charge-eff", "nan"],
                           cwd=HERE, capture_output=True, text=True, timeout=5)
        self.assertEqual(p.returncode, 2)
        self.assertIn("charge_eff", p.stderr)


if __name__ == "__main__":
    unittest.main()
