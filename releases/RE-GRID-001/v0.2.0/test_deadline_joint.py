import unittest,random
from fractions import Fraction as F
from itertools import product
from deadline_joint import solve
class Test(unittest.TestCase):
 def test_independent_corner_paths(self):
    rng=random.Random(1250);cases=0;feasible=0
    for _ in range(42):
      b={"capacity":3,"reserve":1,"initial":1,"charge_kw":rng.choice([1,2]),"discharge_kw":rng.choice([1,2]),"charge_eff":rng.choice([.5,1]),"discharge_eff":rng.choice([.5,1])}
      rows=[]
      for i in range(3):
        a,c=rng.randint(0,2),rng.randint(0,2)
        rows.append({"interval":str(i),"hours":1,"demand_min_kwh":a,"demand_max_kwh":a+1,"generation_min_kwh":c,"generation_max_kwh":c+1})
      checkpoints=[{"after":str(i),"max_cumulative_unserved_kwh":rng.randint(0,5),"min_stored_kwh":rng.randint(1,3),"max_cumulative_curtailed_kwh":rng.randint(0,5)} for i in (0,2)]
      if _%7==0:checkpoints=[{"after":str(i),"max_cumulative_unserved_kwh":10,"min_stored_kwh":1,"max_cumulative_curtailed_kwh":10} for i in (0,2)]
      q=solve({"worksheet":{"battery":b,"intervals":rows},"checkpoints":checkpoints});feasible+=q["status"]=="feasible"
      xs={F(i,4) for i in range(4,13)}
      for bnd in q["constraint_boundaries"]:
        if bnd["initial_kwh"] is not None:xs.add(F(bnd["initial_kwh"]))
      for x in xs:
        ok=True
        for path in product(range(4),repeat=3):
          stock=x;lost=spill=F(0)
          for i,(row,corner) in enumerate(zip(rows,path)):
            load=F(row["demand_max_kwh" if corner&1 else "demand_min_kwh"]);gen=F(row["generation_max_kwh" if corner&2 else "generation_min_kwh"])
            direct=min(load,gen);extra=gen-direct;need=load-direct
            accepted=min(extra,F(b["charge_kw"]),(F(b["capacity"])-stock)/F(b["charge_eff"]));stock+=accepted*F(b["charge_eff"]);spill+=extra-accepted
            delivered=min(need,F(b["discharge_kw"]),(stock-F(b["reserve"]))*F(b["discharge_eff"]));stock-=delivered/F(b["discharge_eff"]);lost+=need-delivered
            for cp in checkpoints:
              if cp["after"]==str(i):ok=ok and lost<=cp["max_cumulative_unserved_kwh"] and stock>=cp["min_stored_kwh"] and spill<=cp["max_cumulative_curtailed_kwh"]
          cases+=1
        r=q["robust_initial_interval"];self.assertEqual(ok,r is not None and F(r[0])<=x<=F(r[1]))
    self.assertGreater(feasible,0);self.assertLess(feasible,42);print("Independent forward endpoint trajectories:",cases,"feasible scenarios:",feasible)
 def test_conflicting_deadlines(self):
    import json
    from pathlib import Path
    d=json.loads(Path(__file__).with_name("deadline-joint-example.json").read_text());self.assertEqual(solve(d)["robust_initial_interval"],["3","137/40"])
    d["checkpoints"][0]["min_stored_kwh"]=4;q=solve(d);self.assertEqual(q["status"],"infeasible");self.assertEqual(q["individually_impossible"],[])
    self.assertGreater(F(q["lower_kwh"]),F(q["upper_kwh"]))
 def test_invalid(self):
    with self.assertRaises(ValueError):solve({})
if __name__=="__main__":unittest.main()
