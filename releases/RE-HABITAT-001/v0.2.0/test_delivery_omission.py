import unittest,itertools,random
from fractions import Fraction as F
from delivery_omission import solve
class Test(unittest.TestCase):
 def test_independent_grid(self):
    rng=random.Random(2220);checks=0
    for _ in range(24):
      c=dict(days=5,crew=1,per_crew=rng.randint(1,3),potable_capacity=8,initial_potable=rng.randint(0,8),reserve=1,waste_capacity=4,initial_waste=1,capture=rng.choice([.5,1]),yield_fraction=rng.choice([.5,1]),throughput=rng.randint(0,3))
      s=[{"name":"early","outages":[[1,2]]},{"name":"split","outages":[[2,2],[4,4]]}]
      d=dict(config=c,scenarios=s,delivery_days=[1,3,5],date_caps_units=[2,3,2],maximum_total_units=5,unit_L=.5,minimum_stock_L=rng.randint(0,3),max_unserved_L=rng.randint(0,3))
      rows=[]
      for alloc in itertools.product(range(3),range(4),range(3)):
       if sum(alloc)>5:continue
       ok=True;loss=[]
       for q,omit in itertools.product(s,[None,1,3,5]):
        p,w=F(c["initial_potable"]),F(c["initial_waste"]);mi=p;un=F(0)
        for day in range(1,6):
         processed=0 if any(i<=day<=j for i,j in q["outages"]) else min(w,F(c["throughput"]))
         w-=processed;p=min(F(8),p+processed*F(c["yield_fraction"])+sum(F(x,2) for x,k in zip(alloc,d["delivery_days"]) if k==day and k!=omit))
         use=min(p,F(c["per_crew"]));p-=use;un+=F(c["per_crew"])-use;w=min(F(4),w+use*F(c["capture"]));mi=min(mi,p)
        ok &= mi>=d["minimum_stock_L"] and un<=d["max_unserved_L"];loss.append(F(c["initial_potable"]+c["initial_waste"])+sum(F(x,2) for x,k in zip(alloc,d["delivery_days"]) if k!=omit)-p-w);checks+=1
       if ok:rows.append((sum(alloc),alloc,max(loss)))
      z=solve(d);best=min((x[0] for x in rows),default=None);self.assertEqual(z["minimum_total_units"],best)
      expected=sorted((a,l) for n,a,l in rows if n==best);actual=sorted((tuple(x["units"]),F(x["worst_losses_L"])) for x in z["minimum_allocations"]);self.assertEqual(actual,expected)
    print("Independent allocation paths:",checks)
 def test_invalid_date_caps(self):
    with self.assertRaises(ValueError):solve({})
