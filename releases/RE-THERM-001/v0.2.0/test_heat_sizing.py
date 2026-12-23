import unittest,itertools
from fractions import Fraction as F
from heat_sizing import size
from test_heat_reserve import M,row
def oracle(mass,stock,days,terminal):
 cap=F(54*mass)
 for day in days:
  for s in day:
   stock*=F(str(s["retention"]));q=F(s["net_w"])*12
   if q>=0:stock=min(cap,stock+min(q,F(s["charge_limit_w"])*12))
   else:
    if -q>F(s["delivery_limit_w"])*12 or -q>stock:return False
    stock+=q
 return stock>=terminal
class Test(unittest.TestCase):
 def test_multiple_service_profiles(self):
  n=0
  for w1,w2,r,terminal in itertools.product((0,10,20),(-5,-15),(.5,1),(0,60)):
   scenarios=[{"name":"normal","days":[[row(w1,1,30),row(w2,r,30)]],"terminal_reserve_wh":terminal},{"name":"low-supply","days":[[row(0,r,30),row(-5,1,30)]],"terminal_reserve_wh":terminal}]
   z=size({"material":M,"mass_candidates_kg":[2,4,6],"scenarios":scenarios})
   for c in z["candidates"]:
    m=int(c["mass_kg"]);cap=m*54
    for x in map(F,range(cap+1)):
     expected=all(oracle(m,x,s["days"],s["terminal_reserve_wh"]) for s in scenarios)
     actual=c["status"]=="feasible" and x>=F(c["common_minimum_initial_wh"])
     self.assertEqual(actual,expected);n+=1
   feasible=[x for x in z["candidates"] if x["status"]=="feasible"]
   self.assertEqual(z["minimum_sampled_mass_kg"],feasible[0]["mass_kg"] if feasible else None)
  print("Independent scenario-stock points:",n)
 def test_rate_impossible(self):
  r=size({"material":M,"mass_candidates_kg":[1,10],"scenarios":[{"name":"limit","days":[[row(0,1,1),row(-2,1,1)]],"terminal_reserve_wh":0}]})
  self.assertIsNone(r["minimum_sampled_mass_kg"])
