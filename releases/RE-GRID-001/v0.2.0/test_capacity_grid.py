import unittest,random
from fractions import Fraction as F
from itertools import product
from capacity_grid import solve
class Test(unittest.TestCase):
 def test_independent_paths(self):
    rng=random.Random(1550);checks=0
    for j in range(20):
      b={"capacity":4,"reserve":1,"initial":1,"charge_kw":rng.choice([1,2]),"discharge_kw":rng.choice([1,2]),"charge_eff":rng.choice([.5,1]),"discharge_eff":rng.choice([.5,1])}
      rows=[]
      for i in range(2):
        a,c=rng.randrange(3),rng.randrange(3);rows.append({"interval":str(i),"hours":1,"demand_min_kwh":a,"demand_max_kwh":a+1,"generation_min_kwh":c,"generation_max_kwh":c+1})
      cp=[{"after":str(i),"max_cumulative_unserved_kwh":rng.randrange(5),"min_stored_kwh":rng.randint(1,4),"max_cumulative_curtailed_kwh":rng.randrange(5)} for i in range(2)]
      r=solve({"worksheet":{"battery":b,"intervals":rows},"checkpoints":cp,"capacities_kwh":[2,3,4,5]})
      for z in r["alternatives"]:
        cap=F(z["capacity_kwh"]);interval=z["robust_initial_interval"];xs={F(i,4) for i in range(4,int(cap*4)+1)}
        if interval:xs.update(map(F,interval))
        for x in xs:
          ok=True
          for path in product(range(4),repeat=2):
            stock=x;loss=spill=F(0)
            for i,(row,corner) in enumerate(zip(rows,path)):
              demand=F(row["demand_max_kwh" if corner&1 else "demand_min_kwh"]);gen=F(row["generation_max_kwh" if corner&2 else "generation_min_kwh"])
              directly=min(demand,gen);extra=gen-directly;need=demand-directly
              charge=min(extra,F(b["charge_kw"]),(cap-stock)/F(b["charge_eff"]));stock+=charge*F(b["charge_eff"]);spill+=extra-charge
              delivered=min(need,F(b["discharge_kw"]),(stock-1)*F(b["discharge_eff"]));stock-=delivered/F(b["discharge_eff"]);loss+=need-delivered
              ok=ok and loss<=cp[i]["max_cumulative_unserved_kwh"] and stock>=cp[i]["min_stored_kwh"] and spill<=cp[i]["max_cumulative_curtailed_kwh"]
            checks+=1
          self.assertEqual(ok,interval is not None and F(interval[0])<=x<=F(interval[1]))
    print("Independent exact forward paths:",checks)
 def test_invalid(self):
    with self.assertRaises(ValueError):solve({})
