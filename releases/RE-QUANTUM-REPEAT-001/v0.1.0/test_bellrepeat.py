import itertools,json,math,subprocess,sys,unittest
from fractions import Fraction as F
from pathlib import Path
import bellrepeat as m

class Repeat(unittest.TestCase):
    def test_independent_path_enumeration(self):
        for persistence in [F(0),F(1,5),F(3,5),F(4,5),F(1)]:
            for p in [[F(1,4)]*4,[F(9,10),F(1,25),F(1,25),F(1,50)]]:
                t=[[persistence*(i==j)+(1-persistence)*w for j,w in enumerate(p)] for i in range(4)]
                for n in (1,3,5):
                    bins=[F(0)]*4
                    for seq in itertools.product(range(4),repeat=n):
                        columns=list(zip(*[format(i,'02b') for i in seq]))
                        result=int(''.join('1' if col.count('1')>n//2 else '0' for col in columns),2)
                        bins[result]+=p[seq[0]]*math.prod(t[a][b] for a,b in zip(seq,seq[1:]))
                    self.assertEqual(m.majority(p,t,n),bins)
    def test_exact_iid_binomial_and_permanent_burst(self):
        for e in (F(0),F(1,20),F(1,4),F(1,2),F(1)):
            p=[(1-e)**2,e*(1-e),e*(1-e),e**2]
            for n in range(1,16,2):
                h=sum(math.comb(n,j)*e**j*(1-e)**(n-j) for j in range(n//2+1,n+1))
                self.assertEqual(m.majority(p,[p]*4,n),[(1-h)**2,h*(1-h),h*(1-h),h*h])
                self.assertEqual(m.majority(p,[[F(i==j) for j in range(4)] for i in range(4)],n),p)
    def test_cli_and_price_of_repetition(self):
        exe=Path(__file__).with_name('bellrepeat.py')
        def call(fn):return subprocess.run([sys.executable,'-I','-B',exe,exe.with_name(fn)],capture_output=True)
        r=call('EXAMPLE.json');self.assertEqual(r.returncode,0,r.stderr)
        a=json.loads(r.stdout);self.assertEqual(a,json.loads(exe.with_name('EXAMPLE-RESULT.json').read_text()))
        self.assertEqual(a['3']['transmitted_bits'],6)
        self.assertGreater(F(a['3']['iid']['average']),F(a['3']['markov']['average']))
        r=call('INVALID.json');self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,b'')
