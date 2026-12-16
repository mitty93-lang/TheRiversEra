import json,subprocess,sys,unittest
from fractions import Fraction as F
from robust_frame import solve
class Test(unittest.TestCase):
    def test_direct_integer_tables_against_independent_coin_grid(self):
        n=0
        for m in range(1,12):
            for a in range(m+1):
                for b in range(m+1):
                    possibilities=[F(p+s,m) for p in range(m+1) for q in range(m+1)
                        for r in [b-p] for s in [m-p-q-r] if min(p,q,r,s)>=0 and p+q==a]
                    best=max(min((F(j,10)*x+F(10-j,10)*(1-x)) for x in possibilities) for j in range(11))
                    z=solve(F(a,m),F(b,m))
                    self.assertEqual(F(z["randomized_worst_identity"]),best)
                    self.assertEqual(list(map(F,z["identity_coupling_interval"])),[min(possibilities),max(possibilities)])
                    n+=1
        self.assertEqual(n,649)
    def test_cli_and_scope(self):
        z=json.loads(subprocess.check_output([sys.executable,"-I","-B","robust_frame.py","EXAMPLE.json"]))
        self.assertEqual((z["randomized_worst_identity"],z["deterministic_worst_identity"]),("1/2","0"))
        with self.assertRaises(ValueError):solve("5/4",0)
if __name__=="__main__":unittest.main()
