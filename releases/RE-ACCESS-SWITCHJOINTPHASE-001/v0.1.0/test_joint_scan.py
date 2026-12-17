from itertools import permutations
from fractions import Fraction as F
import json,subprocess,sys,unittest
from random import Random
from joint_scan import solve
class T(unittest.TestCase):
    def test_independent_clock(self):
        g=Random(62026)
        for n in range(2,7):
            for _ in range(17):
                d=[g.randrange(1,4) for j in range(n)];T=sum(d)
                w=[[g.randrange(1,6) for t in range(T)] for j in range(n)]
                def score(o):
                    ev={};clock=0
                    for i in o:clock+=d[i];ev[clock%T]=i
                    z=0
                    for i,row in enumerate(w):
                        for a,k in enumerate(row):
                            t=a
                            while ev.get(t%T)!=i:t+=1
                            z+=k*(t-a)
                    return F(z,sum(map(sum,w)))
                x=solve(d,w)
                self.assertEqual(min(map(score,permutations(range(n)))),F(x["joint_expected_delay"]))
                self.assertEqual(score(x["joint_order"]),F(x["joint_expected_delay"]))
                self.assertEqual(score(x["factorized_order"]),F(x["factorized_order_delay_under_joint_law"]))
    def test_cli(self):
        x=json.loads(subprocess.check_output([sys.executable,"-I","-B","joint_scan.py","EXAMPLE.json"]))
        self.assertEqual((x["joint_expected_delay"],x["factorized_order_delay_under_joint_law"]),("0","1"))
if __name__=="__main__":unittest.main()
