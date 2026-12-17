from itertools import permutations
from fractions import Fraction as F
import json,subprocess,sys,unittest
from random import Random
from phase_scan import solve
class T(unittest.TestCase):
    def test_exhaustive(self):
        g=Random(550)
        for n in range(2,7):
            for _ in range(17):
                ds=[g.randint(1,3) for i in range(n)];W=sum(ds)
                a=[g.randint(1,3) for i in range(W)];r=[g.randint(1,5) for i in range(n)]
                def score(o):
                    seen={};e=0
                    for i in o:e+=ds[i];seen[i]=e%W
                    z=0
                    for t,count in enumerate(a):
                        for i,p in enumerate(r):
                            u=t
                            while u%W!=seen[i]:u+=1
                            z+=count*p*(u-t)
                    return F(z,sum(a)*sum(r))
                x=solve(ds,a,r)
                self.assertEqual(F(x["expected_periods"]),min(map(score,permutations(range(n)))))
                self.assertEqual(F(x["expected_periods"]),score(x["order"]))
                self.assertEqual(F(solve(ds,[1]*W,r)["expected_periods"]),F(W-1,2))
    def test_cli(self):
        x=json.loads(subprocess.check_output([sys.executable,"-I","-B","phase_scan.py","EXAMPLE.json"]))
        self.assertEqual((x["expected_periods"],x["restart_order_expected_periods"]),("2/5","3/2"))
if __name__=="__main__":unittest.main()
