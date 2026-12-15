import itertools,math,unittest,subprocess,sys,json
from fractions import Fraction as F
from erasurespacing import solve
class Spacing(unittest.TestCase):
    def test_exhaustive(self):
        for p,r in itertools.product((F(0),F(1,4),F(1,2),F(1)),repeat=2):
            t=[[1-p*(1-r),p*(1-r)],[(1-p)*(1-r),1-(1-p)*(1-r)]]
            f=[F(1)]
            row=[F(0),F(1)]
            for _ in range(8):
                row=[sum(row[i]*t[i][j] for i in range(2)) for j in range(2)]
                f.append(row[1])
            for h in range(9):
                for n in range(1,h+2):
                    candidates=[p*math.prod(f[b-a] for a,b in zip(seq,seq[1:])) for seq in itertools.combinations(range(h+1),n)]
                    self.assertEqual(min(candidates),F(solve(dict(stationary_erasure=str(p),correlation=str(r),bell_identity=1,attempts=n,horizon=h))['all_erased']))
    def test_cli(self):
        r=subprocess.run([sys.executable,'-I','-B','erasurespacing.py','EXAMPLE.json'],capture_output=True)
        self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(json.loads(r.stdout)['gaps'],[2,3,3])
        r=subprocess.run([sys.executable,'-I','-B','erasurespacing.py','INVALID.json'],capture_output=True)
        self.assertEqual((r.returncode,r.stdout),(2,b''))
