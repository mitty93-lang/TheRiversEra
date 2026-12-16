from itertools import product
from fractions import Fraction as F
import json, subprocess, sys, unittest
from tariffkink import frontier

class Test(unittest.TestCase):
    def test_exhaustive_source_and_purchase_oracle(self):
        n=0
        for field in product(range(2),repeat=8):
            p=[list(field[:4]),list(field[4:])]
            for c in range(3):
                output=frontier(p,c,1)
                for x in (F(0),F(1,2),F(1),F(3,2),F(3)):
                    costs=[]
                    for b in product(*(range(r[2]+1) for r in p)):
                        for g in product(*(range(r[1]+1) for r in p)):
                            prefix=[0,g[0]+b[0]-p[0][0],sum(g)+sum(b)-sum(r[0] for r in p)]
                            if prefix[-1]==0 and max(prefix)-min(prefix)<=c:costs.append(b[0]*p[0][3]+b[1]*x)
                    got=[r for r in output if F(r["from_price"])<=x and (r["through_price"] is None or x<=F(r["through_price"]))]
                    self.assertEqual(min(costs,default=None), min((r["fixed_cost"]+r["purchased_at_variable_price"]*x for r in got),default=None))
                    n+=1
        self.assertEqual(3840,n)

    def test_cli_cutover(self):
        v=json.loads(subprocess.check_output([sys.executable,"-I","-B","tariffkink.py","EXAMPLE.json"]))
        self.assertEqual([0,1,2,3],[x["purchased_at_variable_price"] for x in v])
        self.assertEqual(["2","2","2","0"],[x["from_price"] for x in v])
        self.assertEqual([None,"2","2","2"],[x["through_price"] for x in v])

if __name__=="__main__":unittest.main()
