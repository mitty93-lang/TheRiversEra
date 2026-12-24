import json,unittest,subprocess,sys
from pathlib import Path
from fractions import Fraction as F
from itertools import product
from math import comb
from shot_workbook import solve
from paulishot import interval
D=Path(__file__).parent
class FamilyTests(unittest.TestCase):
 def test_exact_family_coverage(self):
    # Complete independent binomial enumeration across two distinct toy studies,
    # each observing two axes; validates the explicit four-axis tail allocation.
    n=3; tail=F(1,160)
    bounds=[interval(k,n,tail) for k in range(n+1)]
    for ps in ((F(1,2),F(2,3),F(3,4),F(1)),(F(1,4),F(1,2),F(1,4),F(1,2))):
      masses=[[comb(n,k)*p**k*(1-p)**(n-k) for k in range(n+1)] for p in ps]
      cov=F(0)
      for ks in product(range(n+1),repeat=4):
       if all(bounds[k][0]<=p<=bounds[k][1] for k,p in zip(ks,ps)):
        prob=F(1)
        for axis,k in enumerate(ks):prob*=masses[axis][k]
        cov+=prob
      self.assertGreaterEqual(cov,F(19,20))
    r=solve({"confidence":"19/20","studies":[{"name":"a","shots":{"X":[1,3],"Y":[2,3]}},{"name":"b","shots":{"Y":[3,3],"Z":[0,3]}}]})
    self.assertEqual(r["tail_budget"],"1/160")
 def test_order_interval(self):
    r=solve(json.loads((D/"workbook-example.json").read_text()))
    self.assertEqual(r["comparisons"][0]["status"],"a_higher")
    self.assertEqual(r["comparisons"][1]["status"],"order_unresolved")
    a,b=[list(map(F,x["channel"]["average_fidelity"])) for x in r["studies"][:2]]
    self.assertEqual(list(map(F,r["comparisons"][0]["difference"])),[a[0]-b[1],a[1]-b[0]])
 def test_no_observations(self):
    r=solve({"confidence":"19/20","studies":[{"name":"a","shots":{}},{"name":"b","shots":{}}]})
    self.assertIsNone(r["tail_budget"]);self.assertEqual(r["comparisons"][0]["difference"],["-2/3","2/3"])
 def test_inconsistent(self):
    r=solve({"confidence":"19/20","studies":[{"name":"a","shots":{k:[0,120] for k in "XYZ"}},{"name":"b","shots":{}}]})
    self.assertEqual(r["comparisons"][0]["status"],"inconsistent_model")
 def test_invalid(self):
    for cases in ([],[{"name":"bad/name","shots":{}}],[{"name":"a","shots":{"X":[5,3]}}],[{"name":"a","shots":{}}]*2):
     with self.assertRaises(ValueError):solve({"confidence":"19/20","studies":cases})
 def test_cli(self):
    self.assertEqual(subprocess.check_output([sys.executable,str(D/"shot_workbook.py"),str(D/"workbook-example.json")]),(D/"WORKBOOK-EXPECTED.json").read_bytes())
