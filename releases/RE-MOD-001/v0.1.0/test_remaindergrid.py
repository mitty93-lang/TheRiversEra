import itertools
import json
import math
import subprocess
import sys
import unittest
from remaindergrid import solve

class RemainderTests(unittest.TestCase):
    def test_stanford_pair(self):
        x=solve([(2,5),(3,7)])
        self.assertEqual((x["remainder"],x["modulus"]),(17,35))
    def test_exhaustive_independent_scan(self):
        for a,b,c in itertools.product(range(4),repeat=3):
            for m,n,p in itertools.product(range(1,7),repeat=3):
                s=[(a,m),(b,n),(c,p)]
                base=math.lcm(m,n,p)
                found=[k for k in range(base) if all((k-r)%q==0 for r,q in s)]
                x=solve(s)
                if found:
                    self.assertEqual(found,[x["remainder"]])
                    self.assertEqual(x["modulus"],base)
                else:
                    self.assertEqual(x["status"],"inconsistent")
                    w=x["witness"]
                    self.assertNotEqual(w["difference"]%w["gcd"],0)
    def test_non_coprime(self):
        x=solve([(-1,6),(5,9)])
        self.assertEqual((x["remainder"],x["modulus"]),(5,18))
    def test_redundancy(self):
        self.assertEqual(solve([(1,2),(5,8),(0,1)])["remainder"],5)
    def test_conflict_cli_and_witness(self):
        p=subprocess.run([sys.executable,"-B","remaindergrid.py","0:6","1:9"],capture_output=True)
        self.assertEqual(p.returncode,3)
        self.assertEqual(json.loads(p.stdout)["witness"]["gcd"],3)
    def test_big_integer(self):
        p=10**20+7
        x=solve([(3,p),(3,p+1)])
        self.assertEqual((x["remainder"],x["modulus"]),(3,p*(p+1)))
    def test_cli(self):
        j=json.loads(subprocess.check_output([sys.executable,"-B","remaindergrid.py","2:5","3:7"]))
        self.assertEqual(j["remainder"],17)
    def test_bad_modulus(self):
        with self.assertRaises(ValueError): solve([(3,0)])
