from collections import Counter
from itertools import combinations,product
import unittest
from boundary_failure import solve


def literal(n,k,e,f,b):
    W=list(product('01',repeat=n));best=k
    for cuts in combinations(range(1,n),b):
        states=[set(cuts)]+[set(cuts)-{c} for c in cuts]
        T=[]
        for borders in states:
            V=[]
            for a,c in zip([0,*sorted(borders)],[*sorted(borders),n]):V.append(range(a,c))
            R=[q for q in product(*[[''.join(r) for l in range(len(v)+1) for r in product('01',repeat=l)] for v in V]) if n-sum(map(len,q))<=e]
            M={}
            for w in W:
                M[w]={q for q in R if sum(min(sum(w[i]!=x for i,x in zip(idx,s)) for idx in combinations(v,len(s))) for s,v in zip(q,V))<=f}
            T.append(M)
        for code in combinations(W,k):
            best=min(best,max(max(Counter(q for w in code for q in M[w]).values()) for M in T))
    return best


class Tests(unittest.TestCase):
    def test_inverse_receipts(self):
        count=0
        for n in (2,3,4):
            for k,e,f,b in product((2,4),(0,1),(0,1),range(n)):
                self.assertEqual(literal(n,k,e,f,b),solve(n,k,e,f,b)['minimum_worst_list'])
                count+=1
        self.assertEqual(count,72)
    def test_worst_witness(self):
        for j in range(4):
            z=solve(4,4,1,1,j)
            self.assertEqual(len(z["compatible_codewords"]),z["minimum_worst_list"])
            self.assertLessEqual(len(set(z["installed_boundaries"])-set(z["surviving_boundaries"])),1)
        with self.assertRaises(ValueError):solve(4,4,1,1,4)
