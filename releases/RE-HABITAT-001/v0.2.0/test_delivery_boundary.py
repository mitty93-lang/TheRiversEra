import unittest,random
from fractions import Fraction as F
from delivery_boundary import solve
class Test(unittest.TestCase):
 def test_independent_exhaustive_grid(self):
    rng=random.Random(1350);cases=0;oks=0
    for _ in range(48):
      b={"days":5,"crew":1,"per_crew":rng.randint(1,3),"potable_capacity":8,"initial_potable":rng.randint(0,8),"reserve":1,"waste_capacity":rng.randint(2,6),"initial_waste":1,"capture":rng.choice([.5,1]),"yield_fraction":rng.choice([.5,1]),"throughput":rng.randint(0,3)}
      d={"config":b,"outage_length":2,"outage_starts":[1,2,4],"delivery_days":[1,3,5],"maximum_units":8,"unit_L":.5,"minimum_stock_L":rng.randint(0,3),"max_unserved_L":rng.randint(0,3)}
      r=solve(d);mins=[]
      for row in r["scenarios"]:
        valid=[]
        for v in range(9):
          p,w=F(b["initial_potable"]),F(b["initial_waste"]);minimum=p;unserved=F(0)
          for day in range(1,6):
            process=F(0) if row["outage_start"]<=day<row["outage_start"]+2 else min(w,F(b["throughput"]))
            w-=process;p=min(F(8),p+process*F(b["yield_fraction"])+(F(v,2) if day==row["delivery_day"] else F(0)))
            supplied=min(p,F(b["per_crew"]));p-=supplied;unserved+=F(b["per_crew"])-supplied
            w=min(F(b["waste_capacity"]),w+supplied*F(b["capture"]));minimum=min(minimum,p)
          good=minimum>=d["minimum_stock_L"] and unserved<=d["max_unserved_L"];cases+=1
          if good:valid.append(v)
        expected=min(valid) if valid else None;mins.append(expected);self.assertEqual(row["minimum_units"],expected)
        if valid:self.assertEqual(valid,list(range(expected,9)))
      result=max(mins) if None not in mins else None;self.assertEqual(r["robust_minimum_units"],result);oks+=result is not None
    print("Independent exact discrete forward paths:",cases,"feasible worksheets:",oks)
 def test_validation(self):
    with self.assertRaises(ValueError):solve({})
if __name__=="__main__":unittest.main()
