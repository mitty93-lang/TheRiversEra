from fractions import Fraction as F
from itertools import permutations
from random import Random
import json,subprocess,sys,unittest
from switch_order import solve
class Test(unittest.TestCase):
    def test_exhaustive_orders(self):
        g=Random(32150);N=0
        for n in range(2,7):
            for _ in range(22):
                dw=[g.randint(1,8) for i in range(n)];p=[[g.randint(1,9) for i in range(n)] for j in range(2)]
                def costs(o):
                    z=[sum(dw[i] for i in o[:k+1]) for k in range(n)]
                    return [F(sum(w[i]*t for i,t in zip(o,z)),sum(w)) for w in p]
                best=min(max(costs(o)) for o in permutations(range(n)))
                d=solve(dict(dwell=dw,counts=p));self.assertEqual(best,F(d["worst_mean"]));self.assertEqual(costs(d["order"]),list(map(F,d["profile_means"])));N+=1
        self.assertEqual(N,110)
    def test_cli(self):
        r=json.loads(subprocess.check_output([sys.executable,"-I","-B","switch_order.py","EXAMPLE.json"]))
        self.assertEqual(r["worst_mean"],"21/10");self.assertEqual(r["nominal_profile_means"],["7/5","13/5"])
if __name__=="__main__":unittest.main()
