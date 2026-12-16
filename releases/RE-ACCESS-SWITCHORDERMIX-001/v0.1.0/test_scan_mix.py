from fractions import Fraction as F
from itertools import permutations,combinations
from random import Random
import json,subprocess,sys,unittest
from scan_mix import solve

def oracle(d):
    a,c=d["dwell"],d["counts"];n=len(a)
    lines=set()
    costs={}
    for o in permutations(range(n)):
        t=[sum(a[i] for i in o[:k+1]) for k in range(n)]
        x,y=[F(sum(p[i]*t[k] for k,i in enumerate(o)),sum(p)) for p in c]
        lines.add((x-y,y));costs[o]=x,y
    q={F(0),F(1)}
    for (m,b),(n,a) in combinations(lines,2):
        if m!=n and 0<=(z:=(a-b)/(m-n))<=1:q.add(z)
    return max(min(m*w+b for m,b in lines) for w in q),costs
class T(unittest.TestCase):
    def test_dual_envelope_oracle(self):
        g=Random(22022)
        for n in (2,3,4):
            for k in range(30):
                d={"dwell":[g.randint(1,9) for _ in range(n)],"counts":[[g.randint(1,9) for _ in range(n)] for t in range(2)]}
                expected,c=oracle(d);r=solve(d)
                ws=[(tuple(p["order"]),F(p["probability"])) for p in r["mixture"]]
                self.assertEqual(sum(w for p,w in ws),1)
                self.assertEqual(max(sum(w*c[p][i] for p,w in ws) for i in (0,1)),expected)
                self.assertEqual(F(r["worst_mixed"]),expected)
    def test_cli(self):
        d=json.loads(subprocess.check_output([sys.executable,"-I","-B","scan_mix.py","EXAMPLE.json"]))
        self.assertEqual((d["worst_fixed"],d["worst_mixed"]),("21/10","9/5"))
if __name__=="__main__":unittest.main()
