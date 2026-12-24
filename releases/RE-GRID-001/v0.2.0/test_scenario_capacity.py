import unittest,random
from fractions import Fraction as F
from itertools import product
from scenario_capacity import solve
class Test(unittest.TestCase):
 def test_independent_multi_scenario_paths(self):
    rng=random.Random(1620);checks=0
    for j in range(16):
      b={"capacity":4,"reserve":1,"initial":1,"charge_kw":rng.choice([1,2]),"discharge_kw":rng.choice([1,2]),"charge_eff":rng.choice([.5,1]),"discharge_eff":rng.choice([.5,1])}
      scenarios=[]
      for k in range(2):
        rows=[]
        for i in range(2):
          a,c=rng.randrange(3),rng.randrange(3);rows.append({"interval":str(i),"hours":1,"demand_min_kwh":a,"demand_max_kwh":a+1,"generation_min_kwh":c,"generation_max_kwh":c+1})
        cp=[{"after":str(i),"max_cumulative_unserved_kwh":rng.randrange(5),"min_stored_kwh":rng.randint(1,4),"max_cumulative_curtailed_kwh":rng.randrange(5)} for i in range(2)]
        scenarios.append({"name":str(k),"intervals":rows,"checkpoints":cp})
      r=solve({"battery":b,"scenarios":scenarios,"capacities_kwh":[2,3,4,5]})
      for z in r["alternatives"]:
        cap=F(z["capacity_kwh"]);interval=z["common_initial_interval"];xs={F(i,4) for i in range(4,int(cap*4)+1)}
        if interval:xs.update(map(F,interval))
        for x in xs:
          ok=True
          for s in scenarios:
            for path in product(range(4),repeat=2):
              stock=x;loss=spill=F(0)
              for i,(row,corner) in enumerate(zip(s["intervals"],path)):
                demand=F(row["demand_max_kwh" if corner&1 else "demand_min_kwh"]);gen=F(row["generation_max_kwh" if corner&2 else "generation_min_kwh"])
                direct=min(demand,gen);extra=gen-direct;need=demand-direct
                charge=min(extra,F(b["charge_kw"]),(cap-stock)/F(b["charge_eff"]));stock+=charge*F(b["charge_eff"]);spill+=extra-charge
                served=min(need,F(b["discharge_kw"]),(stock-1)*F(b["discharge_eff"]));stock-=served/F(b["discharge_eff"]);loss+=need-served
                cp=s["checkpoints"][i];ok=ok and loss<=cp["max_cumulative_unserved_kwh"] and stock>=cp["min_stored_kwh"] and spill<=cp["max_cumulative_curtailed_kwh"]
              checks+=1
          self.assertEqual(ok,interval is not None and F(interval[0])<=x<=F(interval[1]))
    print("Independent scenario trajectories:",checks)
 def test_conflict(self):
    import json,copy
    from pathlib import Path;d=json.loads(Path(__file__).with_name("capacity-grid-example.json").read_text());a={"name":"one","intervals":d["worksheet"]["intervals"],"checkpoints":d["checkpoints"]};b=copy.deepcopy(a);b["name"]="two";b["checkpoints"][0]["min_stored_kwh"]=4;b["checkpoints"][0]["max_cumulative_curtailed_kwh"]=2;b["checkpoints"][1]["max_cumulative_curtailed_kwh"]=2
    r=solve({"battery":d["worksheet"]["battery"],"capacities_kwh":[5,6],"scenarios":[a,b]})
    self.assertTrue(r["alternatives"][0]["mutually_conflicting"]);self.assertEqual(r["minimum_common_sampled_capacity"],"6")
