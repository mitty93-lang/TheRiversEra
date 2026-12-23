import unittest, random
from fractions import Fraction as F
from split_delivery import solve

class SplitTest(unittest.TestCase):
    def test_exact_independent_paths(self):
        rng=random.Random(1420);checks=0;feasible=0
        for i in range(30):
            c=dict(days=5,crew=1,per_crew=rng.randint(1,3),potable_capacity=8,initial_potable=rng.randint(0,8),reserve=1,waste_capacity=rng.randint(2,6),initial_waste=1,capture=rng.choice([.5,1]),yield_fraction=rng.choice([.5,1]),throughput=rng.randint(0,3))
            d=dict(config=c,outage_length=2,outage_starts=[1,3,4],delivery_days=[1,4],maximum_total_units=6,unit_L=.5,minimum_stock_L=rng.randint(0,3),max_unserved_L=rng.randint(0,3))
            expected=[]
            for total in range(7):
                winners=[]
                for a in range(total+1):
                    b=total-a;ok=True;losses=[]
                    for start in d["outage_starts"]:
                        p,w=F(c["initial_potable"]),F(c["initial_waste"]);minimum=p;unserved=F(0)
                        for day in range(1,6):
                            q=0 if start<=day<start+2 else min(w,F(c["throughput"]))
                            w-=q;p=min(F(8),p+q*F(c["yield_fraction"])+(F(a,2) if day==1 else F(b,2) if day==4 else 0))
                            supplied=min(p,F(c["per_crew"]));p-=supplied;unserved+=F(c["per_crew"])-supplied;w=min(F(c["waste_capacity"]),w+supplied*F(c["capture"]));minimum=min(minimum,p)
                        losses.append(F(c["initial_potable"]+c["initial_waste"])+F(total,2)-p-w)
                        ok &= minimum>=d["minimum_stock_L"] and unserved<=d["max_unserved_L"];checks+=1
                    if ok:winners.append((a,b,max(losses)))
                if winners:expected=winners;break
            r=solve(d);actual=[(x["early_units"],x["late_units"],F(x["worst_losses_L"])) for x in r["feasible_minimum_allocations"]]
            self.assertEqual(actual,expected)
            if expected:
                feasible+=1;self.assertEqual(r["minimum_total_units"],sum(expected[0][:2]));best=min(expected,key=lambda x:(x[2],x[0]));self.assertEqual(r["least_worst_loss_allocation"]["early_units"],best[0])
            else:self.assertIsNone(r["minimum_total_units"])
        print("Independent rational paths:",checks,"feasible worksheets:",feasible)
    def test_bad_input(self):
        with self.assertRaises(ValueError):solve({})
    def test_zero_budget(self):
        d=dict(config=dict(days=2,crew=1,per_crew=1,initial_potable=10),outage_length=1,outage_starts=[1,2],delivery_days=[1,2],maximum_total_units=0,unit_L=1,minimum_stock_L=1,max_unserved_L=0)
        self.assertEqual(solve(d)["minimum_total_units"],0)
