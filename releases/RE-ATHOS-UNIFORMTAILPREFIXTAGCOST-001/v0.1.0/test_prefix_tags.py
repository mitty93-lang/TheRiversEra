from itertools import product,combinations
from fractions import Fraction
from functools import lru_cache
import unittest
from prefix_tags import solve


@lru_cache(None)
def optimum_tree(w):
    if len(w)<=1:return 0
    return sum(w)+min(optimum_tree(tuple(w[i] for i in range(len(w)) if i in A))+optimum_tree(tuple(w[i] for i in range(len(w)) if i not in A)) for j in range(1,len(w)) for A in combinations(range(len(w)),j) if 0 in A)


def oracle(B,W,e,f,weight,L):
    n=sum(B); M=[]
    for S in [B]+[B[:i]+[B[i]+B[i+1]]+B[i+2:] for i in range(len(B)-1)]:
        q=0; groups=[]
        for b in S:groups.append(range(q,q+b));q+=b
        T={}
        for r in product(*[[''.join(x) for j in range(len(G)+1) for x in product('01',repeat=j)] for G in groups]):
            if n-sum(map(len,r))>e:continue
            for w in W:
                if sum(min(sum(w[i]!=c for i,c in zip(ix,p)) for ix in combinations(G,len(p))) for G,p in zip(groups,r))<=f:
                    T.setdefault(r,set()).add(w)
        M.append(T)
    best=None
    for z in product(range(len(B)),repeat=len(B)):
        U={}
        for i,t in enumerate(z):
            for r,W2 in M[i].items():U.setdefault((t,r),set()).update(W2)
        if max(map(len,U.values()))>L:continue
        w=tuple(sum(v for v,t in zip(weight,z) if t==i) for i in sorted(set(z)))
        x=optimum_tree(w)
        best=x if best is None else min(best,x)
    return None if best is None else Fraction(best,sum(weight))


class Tests(unittest.TestCase):
    def test_independent(self):
        count=0
        for B,W in [([1,1,1],['000','011','101','110']),([1,1,1,1],['0000','0001','0011','1110']),([2,1,1],['0000','1111','0110','1001'])]:
            for e,f,L in product((0,1),(0,1),(1,2,3,4)):
                weights=[8]+[1]*(len(B)-1);v=solve(B,W,e,f,weights,L); target=oracle(B,W,e,f,weights,L)
                self.assertEqual(Fraction(*v['expected_bits']) if v['feasible'] else None,target)
                if v['feasible']:
                    bars=[x['prefix'] for x in v['tags']]
                    self.assertTrue(all(not b.startswith(a) for i,a in enumerate(bars) for j,b in enumerate(bars) if i!=j))
                count+=1
        self.assertEqual(count,48)
    def test_worked(self):
        d=solve([1,1,1,1],['0000','0001','0011','1110'],1,1,[8,1,1,1],3)
        self.assertEqual(d['expected_bits'],[1,1])
        self.assertEqual(d['full_reporting_bits'],[16,11])
