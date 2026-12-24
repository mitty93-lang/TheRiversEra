import unittest,itertools,random
from fractions import Fraction as F
from collections import Counter
from receiver_order_law import solve
class Test(unittest.TestCase):
    def test_independent_occupations(self):
        rng=random.Random(1520);checks=0
        for n in range(1,7):
            for j in range(8):
                p0=F(rng.randrange(5),4);threshold=F(rng.randrange(-4,5),4);ch=[(F(rng.randrange(5),4),F(rng.randrange(5),4)) for _ in range(n)]
                c=Counter()
                for order in itertools.permutations(ch):
                    p=p0
                    for g,q in order:p=p*(1-g)+g*q
                    c[2*p-1]+=1;checks+=1
                r=solve({"state":[0,0,str(2*p0-1)],"channels":[{"gamma":str(g),"ground_weight":str(q)} for g,q in ch],"threshold_z":str(threshold)})
                self.assertEqual({F(x["z"]):x["orders"] for x in r["outcomes"]},c)
                self.assertEqual(F(r["probability_at_or_above"]),F(sum(f for z,f in c.items() if z>=threshold),sum(c.values())))
        print("Independent labeled permutations:",checks)
    def test_degenerate(self):
        r=solve({"state":[0,0,0],"channels":[{"gamma":0,"ground_weight":1}]*4,"threshold_z":0})
        self.assertEqual(r["outcomes"],[{"z":"0","orders":24,"probability":"1"}])
    def test_invalid(self):
        with self.assertRaises(ValueError):solve({"state":[0,0,0],"channels":[],"threshold_z":0})
