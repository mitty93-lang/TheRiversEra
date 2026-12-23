import unittest,itertools
from fractions import Fraction as F
from test_heat_retention import MAT
from test_heat_sequence import s
from heat_startup import startup
class StartupTest(unittest.TestCase):
 def test_reference_cycle_trajectory(self):
    count=0
    for initial,r,q,w,v in itertools.product(range(0,541,60),[0,.5,1],[.5,1],[-10,0,20],[-10,0,20]):
        m={"material":MAT,"days":[[s(w,r),s(v,q)]],"initial_wh":initial,"tolerance_wh":10,"max_cycles":8}
        out=startup(m);l,h=map(F,out["periodic"]["periodic_initial_wh"]);x=F(initial);first=None
        for k,row in enumerate(out["trace"]):
            gap=max(F(0),l-x,x-h)
            self.assertEqual(F(row["stock_wh"]),x);self.assertEqual(F(row["distance_to_periodic_set_wh"]),gap)
            if gap<=10 and first is None:first=k
            for power,ret in [(w,r),(v,q)]:
                x*=F(ret)
                if power>=0:x+=min(540-x,12*power,240)
                else:x-=min(x,-12*power,120)
            count+=1
        self.assertEqual(out["first_cycle_within_tolerance"],first)
        for b in out["steady_balances"]:self.assertEqual(F(b["accepted_wh"]),F(b["delivered_wh"])+F(b["retention_loss_wh"]))
    print("Independent startup state comparisons:",count)
 def test_neutral_and_horizon(self):
    d={"material":MAT,"days":[[s(10,1,10,10),s(-10,1,10,10)]],"initial_wh":540,"tolerance_wh":0,"max_cycles":0}
    self.assertIsNone(startup(d)["first_cycle_within_tolerance"]);d["max_cycles"]=1
    self.assertEqual(startup(d)["first_cycle_within_tolerance"],1)
 def test_exact_contraction(self):
    d={"material":MAT,"days":[[s(10,.5),s(0,.5)]],"initial_wh":0,"tolerance_wh":5,"max_cycles":4}
    r=startup(d);self.assertEqual(r["first_cycle_within_tolerance"],2);self.assertEqual(r["steady_balances"][0]["initial_wh"],"80")
