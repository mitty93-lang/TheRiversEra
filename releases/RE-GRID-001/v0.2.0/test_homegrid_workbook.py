import copy, json, subprocess, sys, unittest
from pathlib import Path
from homegrid_workbook import solve
EX=json.loads(Path("casebook-example.json").read_text())
class TestWorkbook(unittest.TestCase):
 def test_actual_native_combined(self):
    result=solve(EX);self.assertEqual(len(result["scenarios"]),2)
    self.assertEqual(result["shared_capacity"]["minimum_common_sampled_capacity"],"6")
    self.assertEqual(result["shared_capacity"]["alternatives"][0]["common_initial_interval"],None)
    self.assertTrue(result["shared_capacity"]["alternatives"][0]["mutually_conflicting"])
    for scenario in result["scenarios"]:
        self.assertEqual(set(scenario["analysis"]),{"range","zero_unserved","shortfall","deadline_lower","duration","curtailment","deadline_joint","capacity_grid"})
        self.assertAlmostEqual(scenario["analysis"]["range"]["total_unmet_max_kwh"],2.1)
    self.assertEqual(result["scenarios"][0]["analysis"]["deadline_joint"]["robust_initial_interval"],["3","137/40"])
    self.assertEqual(result["scenarios"][1]["analysis"]["deadline_joint"]["robust_initial_interval"],["4","91/20"])
 def test_reversed_range_and_duplicate_scenario(self):
    d=copy.deepcopy(EX);d["scenarios"][0]["intervals"][0]["demand_min_kwh"]=9
    with self.assertRaises(ValueError):solve(d)
    d=copy.deepcopy(EX);d["scenarios"][1]["name"]=d["scenarios"][0]["name"]
    with self.assertRaises(ValueError):solve(d)
 def test_entry_point_receipt(self):
    a=subprocess.run([sys.executable,"-B","homegrid_workbook.py","casebook-example.json"],capture_output=True)
    b=subprocess.run([sys.executable,"-B","homegrid_workbook.py","casebook-example.json","--summary"],capture_output=True)
    self.assertEqual((a.returncode,b.returncode),(0,0));x,y=map(lambda r:json.loads(r.stdout),(a,b))
    self.assertEqual(x["input_sha256"],y["input_sha256"]);self.assertEqual(x["shared_capacity"],y["shared_capacity"])
    self.assertEqual(y["scenario_summaries"][0]["joint_initial_interval"],["3","137/40"])
 def test_bad_input(self):
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        p=Path(t)/"bad.json";p.write_text('{"battery":1,"battery":2}')
        a=subprocess.run([sys.executable,"-B","homegrid_workbook.py",str(p)],capture_output=True)
        self.assertEqual(a.returncode,2);self.assertIn(b"duplicate",a.stderr);self.assertFalse(a.stdout)
