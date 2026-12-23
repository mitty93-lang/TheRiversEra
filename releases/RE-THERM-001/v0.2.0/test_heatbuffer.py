from dataclasses import asdict
import json
from pathlib import Path
import subprocess
import sys
import unittest

from heatbuffer import Material, parse_schedule, run_day

ROOT = Path(__file__).resolve().parent
PROFILE = Material.parse(json.loads((ROOT / "example-material.json").read_text()))
DAY = (ROOT / "example-day.csv").read_text()


class HeatBufferTests(unittest.TestCase):
    def test_example_capacity_and_saturation(self):
        result = run_day(PROFILE, DAY)
        self.assertEqual(result["capacity_components_wh"],
                         {"solid_sensible": 20, "latent": 500, "liquid_sensible": 20})
        for key, value in {"capacity_wh": 540, "accepted_charge_wh": 540,
                           "delivered_wh": 540, "spill_wh": 180, "unmet_wh": 60,
                           "initial_wh": 0, "final_wh": 0, "balance_residual_wh": 0}.items():
            self.assertEqual(result[key], value)

    def test_phase_plateau_and_inverse(self):
        for wh, temp, fraction in [(10, 22, 0), (20, 24, 0), (270, 24, .5),
                                   (520, 24, 1), (530, 26, 1), (540, 28, 1)]:
            with self.subTest(wh=wh):
                result = PROFILE.state(wh)
                self.assertAlmostEqual(result["temperature_c"], temp)
                self.assertAlmostEqual(result["liquid_fraction"], fraction)

    def test_every_interval_conserves_energy(self):
        result = run_day(PROFILE, "minutes,net_w\n30,120\n100,33\n180,-42\n1130,-1\n", 7.3)
        energy = result["initial_wh"]
        for x in result["steps"]:
            self.assertAlmostEqual(x["end_wh"], energy + x["accepted_charge_wh"] - x["delivered_wh"])
            self.assertAlmostEqual(max(x["requested_wh"], 0), x["accepted_charge_wh"] + x["spill_wh"])
            self.assertAlmostEqual(max(-x["requested_wh"], 0), x["delivered_wh"] + x["unmet_wh"])
            self.assertGreaterEqual(x["end_wh"], 0)
            self.assertLessEqual(x["end_wh"], result["capacity_wh"])
            energy = x["end_wh"]
        self.assertAlmostEqual(result["balance_residual_wh"], 0, places=12)

    def test_zero_latent(self):
        m = Material.parse({**asdict(PROFILE), "latent_j_kg": 0})
        result = run_day(m, DAY)
        self.assertEqual(result["capacity_wh"], 40)
        self.assertEqual(result["delivered_wh"], 40)

    def test_initial_capacity_edge_and_idle(self):
        for initial in [0, 123, 540]:
            result = run_day(PROFILE, "minutes,net_w\n1440,0\n", initial)
            self.assertEqual(result["final_wh"], initial)
            self.assertEqual(result["spill_wh"] + result["unmet_wh"], 0)
        for initial in [-1, 541, float("nan")]:
            with self.subTest(initial=initial), self.assertRaises(ValueError):
                run_day(PROFILE, DAY, initial)

    def test_malformed_schedule(self):
        for csv in ("time,w\n1440,2", "minutes,net_w\n60,1",
                    "minutes,net_w\n1440,nan", "minutes,net_w\n.5,10\n1439.5,0",
                    "minutes,net_w\n1440,4,5", "minutes,net_w\n1200,0\n400,0"):
            with self.subTest(csv=csv), self.assertRaises(ValueError):
                parse_schedule(csv)

    def test_reject_invalid_material(self):
        for override in [{"mass_kg": 0}, {"transition_c": 29}, {"latent_j_kg": True},
                         {"unknown": 4}]:
            with self.subTest(override=override), self.assertRaises(ValueError):
                Material.parse({**asdict(PROFILE), **override})

    def test_cli_matches_example(self):
        call = [sys.executable, str(ROOT / "heatbuffer.py"), str(ROOT / "example-material.json"),
                str(ROOT / "example-day.csv")]
        p = subprocess.run(call, text=True, capture_output=True, check=True)
        self.assertEqual(json.loads(p.stdout), json.loads((ROOT / "example-report.json").read_text()))
        p = subprocess.run(call + ["--initial-wh", "99e6"], text=True, capture_output=True)
        self.assertEqual(p.returncode, 2)
        self.assertIn("initial_wh", p.stderr)


if __name__ == "__main__":
    unittest.main()
