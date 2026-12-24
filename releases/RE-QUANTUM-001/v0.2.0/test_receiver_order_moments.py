import unittest,itertools,random
from fractions import Fraction as F
from receiver_order_moments import solve
class Test(unittest.TestCase):
    def test_independent_probability_permutations(self):
        rng=random.Random(1450);cases=0
        for n in range(1,7):
            for i in range(12):
                q0=F(rng.randint(0,4),4);ch=[(F(rng.randint(0,4),4),F(rng.randint(0,4),4)) for _ in range(n)]
                d={"state":[0,0,str(2*q0-1)],"channels":[{"gamma":str(g),"ground_weight":str(q)} for g,q in ch]}
                vals=[]
                for order in itertools.permutations(ch):
                    p=q0
                    for g,q in order:p=(1-g)*p+g*q
                    vals.append(2*p-1);cases+=1
                avg=sum(vals)/len(vals);var=sum((x-avg)**2 for x in vals)/len(vals);r=solve(d)
                self.assertEqual(F(r["mean_z"]),avg);self.assertEqual(F(r["variance_z"]),var);self.assertEqual(F(r["mean_pair_trace_distance_squared"]),var/2)
        print("Independent labeled permutations:",cases)
    def test_single(self):
        q=solve({"state":[0,0,0],"channels":[{"gamma":"1/2","ground_weight":1}]});self.assertEqual(q["variance_z"],"0");self.assertEqual(q["mean_z"],"1/2")
    def test_empty(self):
        with self.assertRaises(ValueError):solve({"channels":[]})
