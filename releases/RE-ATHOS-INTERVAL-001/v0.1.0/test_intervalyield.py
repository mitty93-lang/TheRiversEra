from itertools import combinations
import random
import unittest
from intervalyield import plan

class ExactTest(unittest.TestCase):
    def test_exact(self):
        self.assertEqual(plan([['a',0,2,4],['b',2,4,4],['c',0,4,7]]),{'selected':['a','b'],'value':8})
    def test_brute(self):
        rng=random.Random(7931)
        for _ in range(300):
            starts=[rng.randrange(20) for j in range(8)]
            rows=[[str(j),s,s+rng.randrange(1,5),rng.randrange(20)] for j,s in enumerate(starts)]
            got=plan(rows)
            v=0
            for k in range(9):
                for subset in combinations(rows,k):
                    a=sorted(subset,key=lambda r:r[1])
                    if all(x[2]<=y[1] for x,y in zip(a,a[1:])):
                        v=max(v,sum(x[3] for x in a))
            self.assertEqual(got['value'],v)
    def test_invalid(self):
        with self.assertRaises(ValueError):plan([['a',2,1,4]])
