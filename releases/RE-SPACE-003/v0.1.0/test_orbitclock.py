import json
import math
import subprocess
import sys
import unittest
from pathlib import Path

from orbitclock import C, DAY, GM, GPS_ALTITUDE_KM, OMEGA, R, clock_rates

HERE = Path(__file__).resolve().parent


class ClockRateTests(unittest.TestCase):
    def test_gps_agrees_with_nist_rounded_values(self):
        rates = clock_rates(GPS_ALTITUDE_KM)
        self.assertAlmostEqual(rates.gravitational_us_day, 45, delta=1)
        self.assertAlmostEqual(rates.kinematic_us_day, -7, delta=0.3)
        self.assertAlmostEqual(rates.net_us_day, 38, delta=1)
        self.assertAlmostEqual(rates.orbit_period_minutes, 718, delta=2)
        self.assertAlmostEqual(rates.net_us_day, DAY * 1e6 * rates.net_fraction)

    def test_independent_kinematic_evaluation(self):
        rates = clock_rates(400)
        radius = R + 400e3
        velocity = math.sqrt(GM / radius)
        v_ground = OMEGA * R
        self.assertAlmostEqual(rates.orbit_speed_m_s, velocity)
        self.assertAlmostEqual(rates.kinematic_us_day,
                               (v_ground*v_ground-velocity*velocity)/(2*C*C)*DAY*1e6)

    def test_stationary_ground_comparison(self):
        rotated = clock_rates(20_184)
        rest = clock_rates(20_184, rotating_ground=False)
        self.assertEqual(rest.ground_speed_m_s, 0)
        self.assertAlmostEqual(rest.gravitational_us_day, rotated.gravitational_us_day)
        self.assertGreater(rotated.net_us_day, rest.net_us_day)

    def test_crossover_and_sign(self):
        for rotating in (True, False):
            lo = clock_rates(400, rotating_ground=rotating)
            hi = clock_rates(35_786, rotating_ground=rotating)
            zero = clock_rates(lo.crossover_altitude_km, rotating_ground=rotating)
            self.assertLess(lo.net_us_day, 0)
            self.assertGreater(hi.net_us_day, 0)
            self.assertAlmostEqual(zero.net_us_day, 0, places=10)

    def test_limits_and_monotonicity(self):
        for bad in (-1, 0, 100_001, math.inf, math.nan):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                clock_rates(bad)
        sample = [clock_rates(h).net_us_day for h in (400, 2_000, 10_000, 40_000, 100_000)]
        self.assertEqual(sample, sorted(sample))

    def test_cli_readback(self):
        cmd = [sys.executable, str(HERE / "orbitclock.py")]
        p = subprocess.run(cmd+["20184", "--stationary-ground"], text=True,
                           capture_output=True, check=True)
        report = json.loads(p.stdout)
        self.assertEqual(report["ground_reference"], "stationary_surface")
        self.assertAlmostEqual(report["net_us_day"], clock_rates(20_184, rotating_ground=False).net_us_day)
        p = subprocess.run(cmd+["nan"], text=True, capture_output=True)
        self.assertEqual(p.returncode, 2)
        self.assertIn("altitude", p.stderr)


if __name__ == "__main__":
    unittest.main()
