from fractions import Fraction as F
from itertools import product
import unittest
from waterenergy import solve
class Reference(unittest.TestCase):
    def test_full_binary_control_and_two_balances(self):
        for supply,p,initial in product(product((1,3),repeat=4),(20,30),(0,2)):
            c=dict(water=dict(days=4,crew=1,per_crew=10,potable_capacity=50,initial_potable=p,reserve=5,waste_capacity=20,initial_waste=10,yield_fraction='.9',throughput=14),generation_kwh=list(supply),base_kwh=1,recycler_kwh=1,capacity_kwh=3,initial_kwh=initial,terminal_kwh=1,charging_efficiency=1,discharging_efficiency=1)
            best=[]
            for bits in product((0,1),repeat=4):
                a,b,e=F(p),F(10),initial
                for g,on in zip(supply,bits):
                    used=min(b,14) if on else 0
                    a=min(50,a+F(9,10)*used)-10;b=min(20,b-used+10)
                    e=min(3,e+g-1-on)
                    if a<5 or e<0:break
                else:
                    if e>=1:best.append((sum(bits),-e,[i+1 for i,x in enumerate(bits) if x]))
            r=solve(c);self.assertEqual(r['feasible'],bool(best))
            if best:
                n,e,s=min(best);self.assertEqual((len(r['recycler_on_days']),-F(r['terminal_energy_kwh']),list(r['recycler_on_days'])),(n,e,s))
