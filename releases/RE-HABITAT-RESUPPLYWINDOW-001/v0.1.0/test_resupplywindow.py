import itertools,unittest
from fractions import Fraction as F
from resupplywindow import solve
class Independent(unittest.TestCase):
    def test_exhaustive_delivery_grid(self):
        for days,n,start in itertools.product((3,5,7),(1,2),(8,15,25)):
            c=dict(config=dict(days=days,crew=1,per_crew=10,initial_potable=start,potable_capacity=60,reserve=8,initial_waste=10,waste_capacity=21,yield_fraction='.9',throughput=13),outage_days=n,delivery_days=list(range(1,days+1)),maximum_delivery_L=25,step_L=1)
            r=solve(c)
            def passes(day,tick):
                for k in range(1,days-n+2):
                    p,w=F(start),F(10)
                    for j in range(1,days+1):
                        q=F(0) if k<=j<k+n else min(w,13)
                        p=min(60,p+q*F(9,10)+(tick if j==day else 0))-10
                        if p<8:return False
                        w=min(21,w-q+10)
                return True
            for day,actual in enumerate(r['options'],1):
                want=next((str(x) for x in range(26) if passes(day,x)),None)
                self.assertEqual(actual['required_L'],want)
