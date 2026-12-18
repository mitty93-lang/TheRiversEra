from itertools import combinations,product
from collections import Counter
import unittest
from seam_identity import solve


def direct(B,k,e,f):
    n=sum(B);W=[''.join(x) for x in product('01',repeat=n)]
    S=[B]+[B[:i]+[B[i]+B[i+1]]+B[i+2:] for i in range(len(B)-1)]
    R={w:set() for w in W}
    for i,s in enumerate(S):
        V=[];j=0
        for b in s:V.append(range(j,j+b));j+=b
        for r in product(*[[''.join(q) for a in range(len(v)+1) for q in product('01',repeat=a)] for v in V]):
            if n-sum(map(len,r))>e:continue
            for w in W:
                cost=sum(min(sum(w[j]!=y for j,y in zip(idx,p)) for idx in combinations(v,len(p))) for v,p in zip(V,r))
                if cost<=f:R[w].add((i,r))
    return tuple(min(max(Counter(y for w in z for y in (R[w] if flag else {r for j,r in R[w]})).values()) for z in combinations(W,k)) for flag in (True,False))


class Tests(unittest.TestCase):
    def test_literal_inverse(self):
        count=0
        for B,k,e,f in product(([1,1],[1,1,1],[1,2],[2,1],[1,1,2],[1,2,1],[2,1,1],[1,1,1,1]),(2,4),(0,1),(0,1)):
            z=solve(B,k,e,f)
            self.assertEqual(tuple(z[a]['optimal_worst_list'] for a in ('reported','hidden')),direct(B,k,e,f))
            count+=1
        self.assertEqual(count,64)
    def test_refinement(self):
        z=solve([1,1,1,1],4,1,1)
        self.assertLessEqual(z['reported']['optimal_worst_list'],z['hidden']['optimal_worst_list'])
        with self.assertRaises(ValueError):solve([4],4,1,1)
