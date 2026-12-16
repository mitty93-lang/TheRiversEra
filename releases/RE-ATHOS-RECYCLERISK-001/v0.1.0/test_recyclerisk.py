from fractions import Fraction as F
from itertools import product
from math import comb
import unittest
from recyclerisk import solve,interval
class Independent(unittest.TestCase):
    def test_full_history_risk_curve(self):
        for d,x,q in product((3,4,5),(20,27,39),(10,18)):
            c=dict(days=d,crew=1,per_crew=10,potable_capacity=50,initial_potable=x,reserve=5,waste_capacity=30,initial_waste=10,yield_fraction='.9',throughput=q)
            r=solve(dict(config=c,mean_missed_days=1));v=[0]*(d+1)
            for bits in product((0,1),repeat=d):
                a,b=F(x),F(10)
                for off in bits:
                    z=0 if off else min(b,q)
                    a=min(50,a+F(9,10)*z)-10;b=min(30,b-z+10)
                    if a<5:v[sum(bits)]+=1;break
            self.assertEqual(list(map(F,r['risk_by_outage_count'])),[F(w,comb(d,k)) for k,w in enumerate(v)])
    def test_distribution_grid(self):
        rates=[F(0),F(0),F(1,3),F(1),F(1)]
        for j in range(9):
            m=F(j,2);a,b=interval(rates,m)
            for p in product(range(5),repeat=5):
                if sum(p)==4 and sum(i*x for i,x in enumerate(p))==4*m:
                    r=sum(F(x,4)*y for x,y in zip(p,rates));self.assertTrue(a[0]<=r<=b[0])
            for z,i,k,v in (a,b):
                self.assertEqual((1-v)*i+v*k,m);self.assertEqual((1-v)*rates[i]+v*rates[k],z)
