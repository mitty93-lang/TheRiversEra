from collections import Counter
from math import prod
import unittest
from blockwitness import analyze

def enumerated(n):
    if n==0:
        yield ()
        return
    for sizes in enumerated(n-1):
        yield sizes+(1,)
        for i,count in enumerate(sizes):
            yield sizes[:i]+(count+1,)+sizes[i+1:]

class BlockTests(unittest.TestCase):
    def test_nist(self):
        for n,bell in enumerate((1,1,2,5,15,52,203,877,4140,21147,115975)):
            self.assertEqual(analyze(dict(items=n,allowed_sizes=list(range(1,n+1))))['total'],bell)
    def test_exhaustive(self):
        for n in range(9):
            patterns=Counter(tuple(sorted(x)) for x in enumerated(n))
            for code in range(1<<n):
                sizes={i+1 for i in range(n) if code&(1<<i)}
                expected=[0]*(n+1)
                for pattern,count in patterns.items():
                    if set(pattern)<=sizes:
                        expected[len(pattern)]+=count
                self.assertEqual(analyze(dict(items=n,allowed_sizes=list(sizes)))['by_blocks'],expected)
    def test_pairs_and_invalid(self):
        for n in range(2,42,2):
            self.assertEqual(analyze(dict(items=n,allowed_sizes=[2]))['total'],prod(range(1,n,2)))
        for cfg in ({'items':6,'allowed_sizes':[2,2]},{'items':True,'allowed_sizes':[]},
                    {'items':3,'allowed_sizes':[0]},{'items':129,'allowed_sizes':[]}):
            with self.assertRaises(ValueError):
                analyze(cfg)
