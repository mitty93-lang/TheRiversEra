import json,unittest,itertools,subprocess,sys
from pathlib import Path
from fractions import Fraction as F
from covariance_workbook import solve
def base():return json.loads(Path("workbook-example.json").read_text())
class Workbook(unittest.TestCase):
 def test_sample(self):
    r=solve(base());self.assertEqual(r["output_covariance_exact"],[["1/50","0"],["0","7/200"]]);self.assertEqual(r["contrasts"][0]["variance_exact"],"11/200")
 def test_independent_shocks(self):
    for a,b,c,d in itertools.product((-1,0,1),repeat=4):
        doc=base();doc["covariance"]=[[str(a*a+b*b),str(a*c+b*d)],[str(a*c+b*d),str(c*c+d*d)]]
        r=solve(doc);obs=[(F(a*s+b*t)-F(c*s+d*t),(F(a*s+b*t)+F(c*s+d*t))/2) for s,t in itertools.product((-1,1),repeat=2)]
        self.assertEqual([[F(x) for x in row] for row in r["output_covariance_exact"]],[[sum(x[i]*x[j] for x in obs)/4 for j in range(2)] for i in range(2)])
        self.assertEqual(F(r["contrasts"][0]["variance_exact"]),sum((x-y)**2 for x,y in obs)/4)
 def test_invalid_and_units(self):
    d=base();d["outputs"][1]["unit"]="kg"
    with self.assertRaises(ValueError):solve(d)
    d=base();d["covariance"]=[["1","2"],["2","1"]]
    with self.assertRaises(ValueError):solve(d)
    d=base();d["outputs"][1]["name"]="difference"
    with self.assertRaises(ValueError):solve(d)
 def test_cli(self):
    r=subprocess.check_output([sys.executable,"-B","covariance_workbook.py","workbook-example.json"])
    self.assertEqual(r,Path("WORKBOOK-EXPECTED.json").read_bytes())
