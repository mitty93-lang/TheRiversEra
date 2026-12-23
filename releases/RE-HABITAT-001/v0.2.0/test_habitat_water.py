"""Analytic, boundary, and CLI verification for HabitatWater."""
from dataclasses import replace
from decimal import Decimal as D
from pathlib import Path
import json
import subprocess
import sys
import unittest

from habitat_water import Config, simulate, sensitivity

BASE = Config(days=3, crew=1, per_crew=D("10"), potable_capacity=D("100"),
              initial_potable=D("50"), reserve=D("20"), waste_capacity=D("50"),
              capture=D("1"), yield_fraction=D("0.9"), throughput=D("20"))

class WaterTests(unittest.TestCase):
    def test_one_day_lag_and_nominal_closed_form(self):
        r=simulate(BASE)
        self.assertEqual([x["processed_L"] for x in r["daily"]], [0,10,10])
        self.assertEqual(r["summary"]["end_potable_L"],38)
        self.assertEqual(r["summary"]["end_wastewater_L"],10)
        self.assertEqual(r["summary"]["total_losses_L"],2)

    def test_perfect_allocation_long_run(self):
        r=simulate(replace(BASE,days=1000,yield_fraction=D("1")))
        self.assertEqual(r["summary"]["end_potable_L"],40)
        self.assertEqual(r["summary"]["total_losses_L"],0)
        self.assertEqual(r["summary"]["cumulative_abs_balance_error_L"],0)

    def test_zero_recovery(self):
        r=simulate(replace(BASE,days=6,yield_fraction=D("0")))
        self.assertEqual(r["summary"]["first_reserve_breach_day"],4)
        self.assertEqual(r["summary"]["first_unserved_day"],6)
        self.assertEqual(r["summary"]["unserved_L"],10)
        self.assertEqual(r["daily"][-1]["processed_L"],10)

    def test_outage_retains_feed_and_recovers_backlog(self):
        r=simulate(replace(BASE,outages=((2,2),)))
        self.assertEqual(r["daily"][1]["wastewater_L"],20)
        self.assertEqual(r["daily"][2]["processed_L"],20)
        self.assertEqual(r["summary"]["end_potable_L"],38)

    def test_waste_overflow_and_capture(self):
        r=simulate(replace(BASE,days=1,waste_capacity=D("4"),capture=D(".5")))
        self.assertEqual(r["daily"][0]["wastewater_overflow_L"],1)
        self.assertEqual(r["daily"][0]["uncaptured_L"],5)
        self.assertEqual(r["summary"]["total_losses_L"],6)

    def test_inline_deliveries_and_overflow(self):
        r=simulate(replace(BASE,days=1,deliveries=((1,D("25")),(1,D("40")))))
        self.assertEqual(r["daily"][0]["potable_overflow_L"],15)
        self.assertEqual(r["summary"]["end_potable_L"],90)
        self.assertEqual(r["summary"]["deliveries_L"],65)

    def test_initial_reserve_is_explicit(self):
        r=simulate(replace(BASE,initial_potable=D("19"),deliveries=((1,D("45")),)))
        self.assertEqual(r["summary"]["first_reserve_breach_day"],0)
        self.assertEqual(r["summary"]["min_potable_L"],19)

    def test_invalid_input_rejected(self):
        for param in ({"days":0},{"yield_fraction":D("NaN")},{"outages":((0,2),)},
                      {"initial_potable":D("101")},{"capture":D("1.01")}):
            with self.subTest(param=param), self.assertRaises(ValueError):
                simulate(replace(BASE,**param))

    def test_sensitivity_corner_order(self):
        r=sensitivity(BASE,D("8"),D("10"),D(".8"),D(".98"))
        self.assertEqual(len(r),4)
        self.assertGreater(r[1]["end_potable_L"],r[0]["end_potable_L"])
        self.assertGreater(r[0]["end_potable_L"],r[2]["end_potable_L"])

    def test_seeded_model_grid_conserves_inventory(self):
        from random import Random
        rng=Random(41)
        for _ in range(45):
            c=replace(BASE,days=10,reserve=D("0"),
                capture=D(rng.randint(0,100))/100,
                yield_fraction=D(rng.randint(0,100))/100,
                throughput=D(rng.randint(0,30)), waste_capacity=D(rng.randint(0,50)),
                outages=((2,4),(4,6)),deliveries=((5,D(rng.randint(0,100))),))
            r=simulate(c)
            self.assertEqual(r["summary"]["cumulative_abs_balance_error_L"],0)
            self.assertTrue(all(0<=row["potable_L"]<=c.potable_capacity for row in r["daily"]))
            self.assertTrue(all(0<=row["wastewater_L"]<=c.waste_capacity for row in r["daily"]))

    def test_example_regenerates_via_cli(self):
        root=Path(__file__).parent
        result=subprocess.check_output([sys.executable,str(root/"habitat_water.py"),"--outage","5:10",
            "--sensitivity","3.5","4",".9",".98"],text=True)
        self.assertEqual(json.loads(result),json.loads((root/"example-report.json").read_text()))
        self.assertEqual(json.loads(result)["summary"]["first_reserve_breach_day"],9)

    def test_cli_validation_messages(self):
        result=subprocess.run([sys.executable,str(Path(__file__).with_name("habitat_water.py")),
                               "--outage","4:3"],capture_output=True,text=True)
        self.assertEqual(result.returncode,2)
        self.assertIn("outages must fall within simulated days",result.stderr)

if __name__=="__main__":
    unittest.main()
