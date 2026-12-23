import unittest,itertools,json
from pathlib import Path
from fractions import Fraction as F
from heat_capacity import solve
from test_heat_reserve import row,M
from test_heat_sizing import oracle
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def test_capacity_grid(self):
  count=0
  for w1,w2,r,t in itertools.product((0,10,20),(-5,-15),(.5,1),(0,60)):
   ss=[{"name":"first","days":[[row(w1,1,30),row(w2,r,30)]],"terminal_reserve_wh":t},{"name":"second","days":[[row(0,r,30),row(-5,1,30)]],"terminal_reserve_wh":t}]
   z=solve({"material":M,"scenarios":ss});self.assertEqual(z["status"],"feasible")
   for mass in (1,2,3,4,5,6,7,8,9,10):
    cap=54*mass;expected=all(oracle(mass,F(cap),s["days"],s["terminal_reserve_wh"]) for s in ss)
    self.assertEqual(F(z["minimum_capacity_wh"])<=cap,expected);count+=1
   self.assertEqual(F(z["minimum_mass_kg"])*54,F(z["minimum_capacity_wh"]))
  print("Independent capacity candidate comparisons:",count)
 def test_known_exact(self):
  d=json.loads((H/"capacity-example.json").read_text());z=solve(d)
  self.assertEqual(z["minimum_capacity_wh"],"480");self.assertEqual(z["minimum_mass_kg"],"80/9");self.assertEqual(z["common_initial_wh"],"360")
 def test_zero_retention_impossible(self):
  d={"material":M,"scenarios":[{"name":"zero","days":[[row(0,0,20),row(-5,1,20)]],"terminal_reserve_wh":0}]}
  self.assertEqual(solve(d)["status"],"infeasible")
