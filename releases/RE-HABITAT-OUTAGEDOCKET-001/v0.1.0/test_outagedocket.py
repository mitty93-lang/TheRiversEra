import unittest
from fractions import Fraction as F
from outagedocket import solve
class Outage(unittest.TestCase):
    def test_independent_forward_grid(self):
        for days in (3,5,7):
            for outage in (1,2):
                for delivery in (0,8,16):
                    c=dict(configuration=dict(days=days,crew=1,per_crew=10,potable_capacity=50,reserve=8,initial_waste=10,waste_capacity=20,yield_fraction='.9',throughput=13,deliveries=[[2,delivery]]),outage_days=outage,fill_step_L=1)
                    r=solve(c)
                    for out in r['scenarios']:
                        start=out['start'];expected=None
                        for x in range(8,51):
                            p,w=F(x),F(10)
                            for day in range(1,days+1):
                                q=0 if start<=day<start+outage else min(w,13)
                                p=min(50,p+(delivery if day==2 else 0)+q*F(9,10))-10
                                if p<8:break
                                w=min(20,w-q+10)
                            else:expected=x;break
                        self.assertEqual(out['min_initial_fill_L'],expected)
