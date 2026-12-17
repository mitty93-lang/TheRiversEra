from fractions import Fraction as F
from itertools import product
import json,subprocess,sys,unittest
from mean_blend import solve
class T(unittest.TestCase):
    def test_independent_grid_and_direct_uniform_integrals(self):
        n=0
        for widths in product((F(1,2),F(1),F(3,2)),repeat=3):
            p=[[(str(i-w),str(i+w))] for i,w in enumerate(widths)]
            for k in range(-1,8):
                t=F(k,2);risks=[]
                for i,w in enumerate(widths):
                    a=i-w;b=i+w
                    if t>=b:risks.append((F(0),F(0)))
                    elif t<=a:risks.append((F(1),i-t))
                    else:risks.append(((b-t)/(2*w),(b-t)**2/(4*w)))
                values=[]
                # Mean=1 with profile means 0,1,2 forces equal extreme weights.
                for x in range(7):
                    weights=(F(x,12),F(12-2*x,12),F(x,12))
                    values.append(tuple(sum(q*r[j] for q,r in zip(weights,risks)) for j in range(2)))
                d=solve(p,1,t)
                self.assertEqual(F(d["probability"]["value"]),max(x for x,y in values))
                self.assertEqual(F(d["expected_excess"]["value"]),max(y for x,y in values))
                z=max((y/x for x,y in values if x),default=None)
                self.assertEqual(d["conditional_excess"]["value"] if d["conditional_excess"] else None,None if z is None else str(z))
                n+=1
        self.assertEqual(n,243)
    def test_cli(self):
        z=json.loads(subprocess.check_output([sys.executable,"-I","-B","mean_blend.py","EXAMPLE.json"]))
        self.assertEqual((z["probability"]["value"],z["unconstrained_probability"]),("3/8","3/4"))
        self.assertEqual(z["expected_excess"]["value"],"9/32")
        self.assertFalse(solve([[(0,2)]],9,0)["feasible"])
if __name__=="__main__":unittest.main()
