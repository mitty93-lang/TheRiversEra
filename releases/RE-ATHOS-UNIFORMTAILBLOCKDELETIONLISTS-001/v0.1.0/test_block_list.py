from collections import Counter
from itertools import combinations,product
import unittest
from block_list import solve


def oracle(B,k,e,f):
    n=sum(B); W=[''.join(t) for t in product('01',repeat=n)]
    def per_block(w,r):
        return min(sum(w[t]!=c for t,c in zip(q,r)) for q in combinations(range(len(w)),len(r)))
    R=[r for r in product(*[[''.join(t) for q in range(b+1) for t in product('01',repeat=q)] for b in B]) if n-sum(map(len,r))<=e]
    M={}
    for w in W:
        q=[];i=0
        for b in B:q.append(w[i:i+b]);i+=b
        M[w]={r for r in R if sum(per_block(x,y) for x,y in zip(q,r))<=f}
    return min(max(Counter(r for w in C for r in M[w]).values()) for C in combinations(W,k)),M


class Tests(unittest.TestCase):
    def test_literal_inverse(self):
        for B,k,e,f in product(([2],[1,1],[3],[1,2],[1,1,1],[4],[2,2],[1,1,2],[1,1,1,1]),(2,4),(0,1),(0,1)):
            o,R=oracle(B,k,e,f);x=solve(B,k,e,f)
            self.assertEqual(o,x['minimum_worst_list'])
            self.assertEqual(x['compatible'],[w for w in x['codebook'] if tuple(x['worst_receipt']) in R[w]])
    def test_refinement(self):
        for f in (0,1):
            z=[solve(B,4,1,f)['minimum_worst_list'] for B in ([4],[2,2],[1,1,2],[1,1,1,1])]
            self.assertEqual(z,sorted(z,reverse=True))
        with self.assertRaises(ValueError):solve([0,2],2,1,1)
