import unittest,random
from fractions import Fraction as F
from timing_envelope import solve
class Test(unittest.TestCase):
 def test_independent_paths(self):
    rng=random.Random(1320);cases=0
    for i in range(48):
      b={"days":6,"crew":1,"per_crew":rng.randint(1,4),"potable_capacity":8,"initial_potable":rng.randint(0,8),"reserve":2,"waste_capacity":rng.randint(2,8),"initial_waste":1,"capture":rng.choice([.5,1]),"yield_fraction":rng.choice([.5,1]),"throughput":rng.randint(0,4)}
      d={"config":b,"outage_length":2,"outage_starts":list(range(1,6)),"delivery_volume_L":rng.randint(0,5),"delivery_days":list(range(1,7))}
      z=solve(d);self.assertEqual(z["scenario_count"],30)
      for r in z["scenarios"]:
        p,w=map(F,(b["initial_potable"],b["initial_waste"]));minimum=p;unserved=loss=F(0);breach=0 if p<2 else None;short=None
        for day in range(1,7):
          processed=F(0) if r["outage_start"]<=day<=r["outage_end"] else min(w,F(b["throughput"]))
          recovered=processed*F(b["yield_fraction"]);w-=processed;p+=recovered+F(d["delivery_volume_L"] if day==r["delivery_day"] else 0);loss+=processed-recovered
          spill=max(F(0),p-8);p-=spill;loss+=spill;demand=F(b["per_crew"]);supplied=min(p,demand);p-=supplied;unserved+=demand-supplied
          if supplied<demand and short is None:short=day
          captured=supplied*F(b["capture"]);loss+=supplied-captured;w+=captured;spill=max(F(0),w-b["waste_capacity"]);w-=spill;loss+=spill
          if p<2 and breach is None:breach=day
          minimum=min(minimum,p)
        self.assertEqual(tuple(F(r[k]) for k in ("minimum_L","end_supply_L","unserved_L","losses_L")),(minimum,p,unserved,loss))
        self.assertEqual((r["first_breach"],r["first_shortage"]),(breach,short));cases+=1
      for k,bounds in z["extrema"].items():
        self.assertEqual(bounds["minimum"],min(r[k] for r in z["scenarios"]));self.assertEqual(bounds["maximum"],max(r[k] for r in z["scenarios"]))
        self.assertEqual(len(bounds["max_witnesses"]),sum(r[k]==bounds["maximum"] for r in z["scenarios"]))
    print("Independent rational timing scenario paths:",cases)
 def test_invalid(self):
    d={"config":{"days":6},"outage_length":2,"outage_starts":[1,1],"delivery_days":[1],"delivery_volume_L":1}
    with self.assertRaises(ValueError):solve(d)
    with self.assertRaises(ValueError):solve(d|{"outage_starts":[6]})
if __name__=="__main__":unittest.main()
