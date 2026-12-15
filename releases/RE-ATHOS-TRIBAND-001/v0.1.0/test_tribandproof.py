from fractions import Fraction as F
from pathlib import Path
import random,json,unittest
from tribandproof import solve
class BandTest(unittest.TestCase):
    def test_hand(self):
        self.assertEqual(solve(json.loads(Path('EXAMPLE.json').read_text())),json.loads(Path('EXAMPLE-RESULT.json').read_text()))
    def test_dense_product_oracle(self):
        rng=random.Random(1140)
        for _ in range(150):
            q=rng.randrange(1,15);a=[[0]*q for _ in range(q)]
            for i in range(q):
                for j in (i-1,i+1):
                    if 0<=j<q:a[i][j]=rng.randint(-3,3)
                a[i][i]=(sum(abs(v) for v in a[i])+1)*rng.choice([-1,1])
            x=[F(rng.randint(-14,14),rng.randrange(1,9)) for _ in range(q)]
            y=[sum(v*w for v,w in zip(row,x)) for row in a]
            got=solve({'lower':[a[i+1][i] for i in range(q-1)],'upper':[a[i][i+1] for i in range(q-1)],'diagonal':[a[i][i] for i in range(q)],'rhs':list(map(str,y))})
            self.assertEqual(list(map(F,got['solution'])),x)
            self.assertEqual(got['max_absolute_residual'],'0')
    def test_reject(self):
        with self.assertRaises(ValueError):solve(json.loads(Path('INVALID.json').read_text()))
