from fractions import Fraction as F
from itertools import product
import unittest
from linkattribution import solve
class Forward(unittest.TestCase):
    def test_exact_independent_convolution_grid(self):
        grid=[tuple(F(x,4) for x in p) for p in product(range(5),repeat=4) if sum(p)==4]
        for a in grid:
            families={}
            for p in grid:
                b=tuple(sum(a[i]*p[i^j] for i in range(4)) for j in range(4))
                families.setdefault(b,[]).append(p)
            for b,family in families.items():
                r=solve(dict(known=list(map(str,a)),observed=list(map(str,b))))
                for k,q in enumerate(r['components']):
                    for m,fn in (('minimum',min),('maximum',max)):
                        witness=list(map(F,q[m]['witness']))
                        self.assertEqual(tuple(sum(a[i]*witness[i^j] for i in range(4)) for j in range(4)),b)
                        self.assertEqual(F(q[m]['probability']),fn(p[k] for p in family))
