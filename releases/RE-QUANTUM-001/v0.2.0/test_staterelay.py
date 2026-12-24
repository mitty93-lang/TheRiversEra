import json
import math
import subprocess
import sys
import unittest
from pathlib import Path
from staterelay import simulate, validate

ROOT = Path(__file__).resolve().parent


class TeleportationTests(unittest.TestCase):
    def test_all_branches_with_asymmetry_and_phase(self):
        z = validate(0.3-0.8j, -0.1+0.4j)
        report = simulate(*z)
        self.assertEqual([x["alice_bits"] for x in report["branches"]], ["00","01","10","11"])
        self.assertEqual([x["correction_order"] for x in report["branches"]], [[],["X"],["Z"],["X","Z"]])
        for row in report["branches"]:
            self.assertAlmostEqual(row["probability"], 0.25)
            self.assertAlmostEqual(row["ideal_fidelity"], 1)
            for got, want in zip(row["ideal_bob_amplitudes"], z):
                self.assertAlmostEqual(complex(*got), want)

    def test_noise_extremes_and_break_even(self):
        for p in (0, .25, 2/3, 1):
            report = simulate(1, 1j, p)
            self.assertAlmostEqual(sum(r["probability"] for r in report["branches"]), 1)
            self.assertAlmostEqual(report["mean_channel_fidelity"], 1-p/2)
        self.assertAlmostEqual(simulate(1, 1j, 2/3)["mean_channel_fidelity"], 2/3)

    def test_z_baseline_six_axes_average(self):
        states = [(1,0),(0,1),(1,1),(1,-1),(1,1j),(1,-1j)]
        results = [simulate(a,b)["classical_z_measure_prepare_fidelity"] for a,b in states]
        self.assertAlmostEqual(sum(results)/6, 2/3)

    def test_rejects_non_states_and_illegal_noise(self):
        for args in [(0,0,0), (math.nan,1,0), (1,0,-.1), (1,0,1.1), (1,0,math.inf)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                simulate(*args)

    def test_cli_json_and_helpful_error(self):
        cmd = [sys.executable, str(ROOT/"staterelay.py")]
        result = subprocess.run(cmd+["--alpha","1","--beta","0.5j","--noise",".8"],
                                capture_output=True, text=True, check=True)
        report = json.loads(result.stdout)
        self.assertAlmostEqual(report["mean_channel_fidelity"], .6)
        bad = subprocess.run(cmd+["--alpha","0","--beta","0"],
                             capture_output=True, text=True)
        self.assertEqual(bad.returncode, 2)
        self.assertIn("nonzero state", bad.stderr)


if __name__ == "__main__":
    unittest.main()
