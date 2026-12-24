import json,unittest,itertools,subprocess,sys
from pathlib import Path
from fractions import Fraction as F
from staterelay_workbook import solve
def fixture():return json.loads(Path("workbook-example.json").read_text())
class Workbook(unittest.TestCase):
 def test_native_joined_report(self):
    r=solve(fixture());s=r["separate_channel_study"];self.assertEqual(s["order_moments"]["mean_z"],"7/48")
    self.assertEqual(s["order_probability"]["probability_at_or_above"],"1/2");self.assertEqual(s["effective_pair_contraction"]["ratio_squared"],"1/4")
    self.assertEqual(s["composition"]["output_z"],"0")
 def test_independent_order(self):
    d=fixture();s=d["channel_study"];z=F(s["state"][2]);cases=[]
    for p in itertools.permutations(s["channels"]):
        x=z
        for c in p:
            g,q=map(F,(c["gamma"],c["ground_weight"]));x=(1-g)*x+g*(2*q-1)
        cases.append(x)
    r=solve(d)["separate_channel_study"]["order_probability"]
    self.assertEqual(F(r["mean_z"]),sum(cases)/len(cases));self.assertEqual(F(r["variance_z"]),sum((x-F(r["mean_z"]))**2 for x in cases)/len(cases))
 def test_bad(self):
    d=fixture();d["channel_study"]["state"]=["1","1","1"]
    with self.assertRaises(ValueError):solve(d)
    d=fixture();d["teleportation"]["alpha"]=["1e999999","0"]
    with self.assertRaises(ValueError):solve(d)
 def test_cli(self):
    r=subprocess.check_output([sys.executable,"-B","staterelay_workbook.py","workbook-example.json"]);self.assertEqual(r,Path("WORKBOOK-EXPECTED.json").read_bytes())
