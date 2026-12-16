from fractions import Fraction as F
from itertools import product
import unittest
from recoverygate import solve
class Reference(unittest.TestCase):
    def test_independent_full_grid(self):
        for days,p,rate,cap in product((4,6,8),(24,36,42),(10,16),(F(1,2),F(4,5))):
            n=2
            config=dict(days=days,crew=1,per_crew=10,potable_capacity=60,initial_potable=p,reserve=8,waste_capacity=25,initial_waste=10,throughput=rate)
            c=dict(config=config,capture_interval=[str(float(cap)),'1'],outage_days=n,grid_divisions=10)
            def passes(j):
                for s in range(1,days-n+2):
                    a,b=F(p),F(10)
                    for k in range(1,days+1):
                        q=F(0) if s<=k<s+n else min(b,rate)
                        a=min(60,a+q*F(j,10))-10
                        if a<8:return False
                        b=min(25,b-q+10*cap)
                return True
            w=next((F(j,10) for j in range(11) if passes(j)),None)
            z=solve(c);self.assertEqual(F(z['minimum_yield']) if z['feasible'] else None,w)
