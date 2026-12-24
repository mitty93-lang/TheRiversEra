import itertools,json
from fractions import Fraction
from pathlib import Path
import subprocess,sys,unittest
from rankaudit import result,ranks
P=Path(__file__).resolve().parent
def spec(xs,ys):return {'pairs':[[str(a),str(b)] for a,b in zip(xs,ys)]}
class Tests(unittest.TestCase):
    def test_midrank(self):
        self.assertEqual(ranks([2,1,2])[0],[5,2,5])
    def test_untied_formula(self):
        for p in itertools.permutations(range(1,6)):
            a=result(spec(range(1,6),p))
            rho=1-Fraction(6*sum((i-j)**2 for i,j in enumerate(p,1)),5*(5**2-1))
            self.assertEqual(Fraction(a['rho_squared_exact']),rho**2)
            self.assertEqual(a['doubled_rank_dot']>0,rho>0)
    def test_reference_tied_oracle(self):
        x,y=[1,2,2,4,5],[7,7,8,9,6]
        def average(xs):
            return [1+sum(j<i for j in xs)+Fraction(sum(j==i for j in xs)-1,2) for i in xs]
        u,v=average(x),average(y);m=Fraction(3)
        dot=sum((a-m)*(b-m) for a,b in zip(u,v))
        d=sum((a-m)**2 for a in u)*sum((b-m)**2 for b in v)
        a=result(spec(x,y))
        self.assertEqual(Fraction(a['rho_squared_exact']),Fraction(dot**2,d))
        self.assertEqual(a['ties']['first'],dict(groups=1,observations=2))
    def test_monotonic_with_ties(self):
        a=result(spec([2,2,5,8],[-4,-4,3,49]))
        self.assertEqual(a['spearman_rho'],'1')
    def test_undefined_bad_and_max(self):
        for d in (spec([1,1],[1,2]),spec([1],[2]),spec(['nan','4'],[1,2]),{'pairs':[[]]}):
            with self.assertRaises(ValueError):result(d)
        self.assertEqual(result(spec(range(10000),reversed(range(10000))))['spearman_rho'],'-1')
    def test_cli(self):
        cmd=[sys.executable,str(P/'rankaudit.py')]
        r=subprocess.run(cmd+[str(P/'example.json')],check=True,capture_output=True)
        self.assertEqual(r.stdout,(P/'EXPECTED.json').read_bytes())
        r=subprocess.run(cmd+[str(P/'missing')],capture_output=True)
        self.assertEqual((r.returncode,r.stdout),(2,b''))
