import itertools
import json
from fractions import Fraction as F
from pathlib import Path
import subprocess
import sys
import unittest
from dutyslot import solve

ROOT=Path(__file__).resolve().parent

def scenario(g=8,day=2,night=2,duty=1,capacity=3,step="1/20",charge=8,discharge=8,ec=1,ed=1):
    return {"edges":[{"id":"day","from":"A","to":"B","segments":[[1,g,1,day,duty]]},
                     {"id":"night","from":"B","to":"A","segments":[[1,0,1,night,0]]}],
            "start":"A","energy_step_j":step,"capacity_j":capacity,"reserve_j":0,
            "charge_w":charge,"discharge_w":discharge,"eta_charge":ec,"eta_discharge":ed}

class DutySlot(unittest.TestCase):
    def test_independent_lossless_and_efficiency_bounds(self):
        n=0
        for g,day,night,duty,ec in itertools.product([3,4,5],[0,1],[1,2],["1/2","1"],["1/2","1"]):
            usable=3
            ed=F(1)
            target=F(night)/F(ec)/ed
            spec=scenario(g,day,night,duty,usable,"1/4",ec=ec)
            z=solve(spec)
            if g-day>=target:
                exact=((g-day-target)*1000/F(duty))//1
                self.assertIn(z["status"],{"certified_exact","certified_interval"})
                self.assertLessEqual(z["lower_optional_mw"],exact,(spec,z))
                self.assertGreaterEqual(z["upper_optional_mw"],exact,(spec,z))
            else:
                self.assertNotEqual(z["status"],"certified_exact")
                self.assertNotEqual(z["status"],"certified_interval")
            n+=1
        self.assertEqual(n,48)
    def test_closed_form_example_and_delivered_work(self):
        z=solve(scenario())
        self.assertEqual(z["lower_optional_mw"],4000)
        self.assertGreaterEqual(z["upper_optional_mw"],4000)
        self.assertEqual(z["guaranteed_work_by_edge"]["day"]["guaranteed_useful_j"],"4")
        self.assertEqual(z["guaranteed_work_by_edge"]["night"]["guaranteed_useful_j"],"0")
    def test_mandatory_load_failure_and_finite_grid_uncertainty_separate(self):
        self.assertEqual(solve(scenario(discharge=1))["status"],"mandatory_load_infeasible")
        self.assertEqual(solve(scenario(g=3,day=1,night=2,step=3))["status"],"mandatory_load_not_certified_at_this_grid")
    def test_reachable_discharge_ceiling(self):
        z=scenario(g=0,day=0,night=0,duty=1,capacity=2,step=1,discharge=1)
        z["edges"][1]["segments"]=[[1,2,1,0,0]]
        e=solve(z)
        self.assertEqual((e["lower_optional_mw"],e["upper_optional_mw"]),(1000,1000))
        self.assertFalse(e["upper_exclusion"]["feasible"])
    def test_unreachable_edge_not_used(self):
        s=scenario()
        s["edges"].append({"id":"unreachable","from":"Z","to":"Z","segments":[[1,0,1,999,1]]})
        e=solve(s)
        self.assertEqual(e["reachable_edges"],["day","night"])
        self.assertEqual(e["lower_optional_mw"],4000)
    def test_cli_and_no_optional_windows(self):
        got=subprocess.run([sys.executable,"-I","dutyslot.py","EXAMPLE.json"],cwd=ROOT,text=True,capture_output=True)
        self.assertEqual(got.returncode,0,got.stderr)
        self.assertEqual(json.loads(got.stdout)["lower_optional_mw"],4000)
        s=scenario()
        for e in s["edges"]:e["segments"][0][-1]=0
        with self.assertRaisesRegex(ValueError,"no reachable optional"):solve(s)
    def test_example_record_exact(self):
        got=solve(json.loads((ROOT/"NASA-TIMING.json").read_text()))
        self.assertEqual(got,json.loads((ROOT/"NASA-RESULT.json").read_text()))
        self.assertEqual((got["lower_optional_mw"],got["upper_optional_mw"]),(696677,698651))
if __name__=="__main__":unittest.main()
