from collections import Counter
from itertools import combinations,product
import unittest
from deletion_list import solve


def oracle(n,k,e,f,marked):
    W=[''.join(t) for t in product('01',repeat=n)]
    if marked:
        R=[''.join(t) for t in product('01*',repeat=n) if t.count('*')<=e]
        def ok(w,r):return sum(x!=y for x,y in zip(w,r) if y!='*')<=f
    else:
        R=[''.join(t) for z in range(n-e,n+1) for t in product('01',repeat=z)]
        def ok(w,r):
            # Literal minimum mismatch over all length-compatible embeddings.
            return any(sum(w[j]!=r[i] for i,j in enumerate(J))<=f for J in combinations(range(n),len(r)))
    M={w:{r for r in R if ok(w,r)} for w in W}
    value=min(max(Counter(r for w in C for r in M[w]).values()) for C in combinations(W,k))
    return value,M


class Test(unittest.TestCase):
    def test_independent_inverse_receipt_table(self):
        for n,k,e,f,m in product(range(2,5),(2,4),(0,1),(0,1),(False,True)):
            a=solve(n,k,e,f,m);o,tab=oracle(n,k,e,f,m)
            self.assertEqual(a['minimum_worst_list'],o)
            self.assertEqual(a['compatible'],[w for w in a['codebook'] if a['worst_receipt'] in tab[w]])
    def test_refinement_and_validation(self):
        for n in range(2,5):
            a=solve(n,4,1,1,True);b=solve(n,4,1,1,False)
            self.assertLessEqual(a['minimum_worst_list'],b['minimum_worst_list'])
        with self.assertRaises(ValueError):solve(4,4,1,1,1)

if __name__=='__main__':unittest.main()
