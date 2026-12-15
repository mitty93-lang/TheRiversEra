from itertools import product
import unittest
from cyclicreserve import solve

def exhaustive(a):
    upper=sum(-x for x in a if x<0)
    for cap in range(upper+1):
        for start in range(cap+1):
            states={start}
            for x in a:
                states={t for s in states for t in range(min(s+x,cap)+1)}
                if not states:
                    break
            if start in states:
                return cap
    return None

class CycleTests(unittest.TestCase):
    def test_oracle_and_witness(self):
        for n in range(1,6):
            for a in product(range(-2,3), repeat=n):
                r=solve(dict(net_wh=list(a)))
                expected=exhaustive(a)
                self.assertEqual(r['feasible'],expected is not None)
                if expected is not None:
                    self.assertEqual(r['min_capacity_mwh'],1000*expected)
                    s,c=r['boundary_storage_mwh'],r['curtailed_mwh']
                    self.assertEqual(s[0],s[-1])
                    self.assertTrue(all(0<=v<=1000*expected for v in s))
                    self.assertTrue(all(t>=0 for t in c))
                    self.assertEqual([s[i]+1000*x-c[i] for i,x in enumerate(a)],s[1:])
                    k,h=r['binding_interval']['start'],r['binding_interval']['length']
                    self.assertEqual(-1000*sum(a[(k+j)%n] for j in range(h)),1000*expected)
    def test_wrapping_and_decimals(self):
        r=solve(dict(net_wh=['-0.125','0.250','-0.125']))
        self.assertEqual((r['min_capacity_mwh'],r['net_mwh']),(250,0))
        self.assertEqual(r['binding_interval'],dict(start=2,length=2,wraps=True))
        r=solve(dict(net_wh=[-3,10,-2]))
        self.assertEqual((r['min_capacity_mwh'],sum(r['curtailed_mwh'])),(5000,5000))
    def test_impossible_and_invalid(self):
        self.assertFalse(solve(dict(net_wh=[1,-2]))['feasible'])
        for x in (0.1,'0.0001',True,'3Wh'):
            with self.assertRaises(ValueError):
                solve(dict(net_wh=[x]))
