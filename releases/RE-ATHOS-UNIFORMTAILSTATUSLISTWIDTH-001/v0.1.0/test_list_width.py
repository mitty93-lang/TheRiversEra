import unittest
from itertools import product,combinations
from collections import Counter
from list_width import solve


def oracle(n,k,e,f):
    W=list(product('01',repeat=n)); R=list(product('01*',repeat=n))
    allowed={w:{r for r in R if r.count('*')<=e and sum(x!=y for x,y in zip(w,r) if y!='*')<=f} for w in W}
    best=k
    for c in combinations(W,k):
        hist=Counter(r for w in c for r in allowed[w])
        best=min(best,max(hist.values()))
    return best


class Test(unittest.TestCase):
    def test_full_no_symmetry(self):
        c=0
        for n in range(2,5):
            for k,e,f in product((2,3,4),(0,1),(0,1)):
                self.assertEqual(oracle(n,k,e,f),solve(n,k,e,f)['minimum_worst_list'])
                c+=1
        self.assertEqual(c,36)
    def test_certificate(self):
        for e in (0,1):
            for n in (2,3,4,5):
                a=solve(n,4,e,1)
                r=a['worst_receipt']
                c=[w for w in a['code'] if r.count('*')<=e and sum(x!=y for x,y in zip(w,r) if y!='*')<=1]
                self.assertEqual(c,a['compatible_codewords'])
                self.assertEqual(len(c),a['minimum_worst_list'])
        self.assertEqual([solve(n,4,0,1)['minimum_worst_list'] for n in (2,3,4,5)],[3,2,2,1])
    def test_validation(self):
        with self.assertRaises(ValueError):solve(6,4,1,1)
        with self.assertRaises(ValueError):solve(1,4,1,1)
