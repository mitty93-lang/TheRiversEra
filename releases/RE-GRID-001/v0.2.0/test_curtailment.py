import unittest,random
from itertools import product
from fractions import Fraction as F
from curtailment import solve
class Test(unittest.TestCase):
 def test_independent_endpoint_paths(self):
    rng=random.Random(1220);cases=0
    for _ in range(40):
      b={"capacity":3,"reserve":1,"initial":1,"charge_kw":rng.choice([1,2]),"discharge_kw":rng.choice([1,2]),"charge_eff":rng.choice([.5,1]),"discharge_eff":rng.choice([.5,1])}
      rows=[]
      for i in range(3):
        a,c=rng.randint(0,2),rng.randint(0,2)
        rows.append({"interval":str(i),"hours":1,"demand_min_kwh":a,"demand_max_kwh":a+1,"generation_min_kwh":c,"generation_max_kwh":c+1})
      u,z=F(rng.randint(0,5)),F(rng.randint(0,5))
      q=solve({"worksheet":{"battery":b,"intervals":rows},"unserved_budget_kwh":int(u),"curtailed_budget_kwh":int(z)})
      def interp(pts,initial):
        pts=[(F(p["initial_kwh"]),F(p["curtailed_kwh"])) for p in pts]
        if initial==pts[-1][0]:return pts[-1][1]
        for (a,c),(v,w) in zip(pts,pts[1:]):
          if a<=initial<=v:return c+(w-c)*(initial-a)/(v-a)
        raise AssertionError("outside")
      points={F(i,4) for i in range(4,13)}
      for k in ("minimum_initial_for_worst_unserved","maximum_initial_for_worst_curtailment"):
        if q[k] is not None:points.add(F(q[k]))
      for initial in points:
        outcomes=[]
        for path in product(range(4),repeat=3):
          stock=initial;lost=spill=F(0)
          for row,i in zip(rows,path):
            load=F(row["demand_max_kwh" if i&1 else "demand_min_kwh"]);gen=F(row["generation_max_kwh" if i&2 else "generation_min_kwh"]);direct=min(load,gen);need=load-direct;extra=gen-direct
            accepted=min(extra,F(b["charge_kw"]),(F(b["capacity"])-stock)/F(b["charge_eff"]));stock+=accepted*F(b["charge_eff"])
            delivered=min(need,F(b["discharge_kw"]),(stock-F(b["reserve"]))*F(b["discharge_eff"]));stock-=delivered/F(b["discharge_eff"])
            spill+=extra-accepted;lost+=need-delivered
          outcomes.append((lost,spill));cases+=1
        self.assertEqual(max(x[1] for x in outcomes),interp(q["curtailment_high_corner"],initial));self.assertEqual(min(x[1] for x in outcomes),interp(q["curtailment_low_corner"],initial))
        r=q["all_trajectory_initial_interval"];self.assertEqual(all(a<=u and c<=z for a,c in outcomes),r is not None and F(r[0])<=initial<=F(r[1]))
    print("Independent interval endpoint trajectories:",cases)
 def test_invalid(self):
    with self.assertRaises(ValueError):solve({})
if __name__=="__main__":unittest.main()
