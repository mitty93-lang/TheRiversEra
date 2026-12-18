from fractions import Fraction
from itertools import combinations,product
from functools import lru_cache
import unittest
from asymmetric_tag import solve


def oracle(B,W,e,f,weights,cap,costs):
    n=sum(B);T=[]
    for S in [B]+[B[:i]+[B[i]+B[i+1]]+B[i+2:] for i in range(len(B)-1)]:
        end=0;G=[]
        for q in S:G.append(range(end,end+q));end+=q
        M={}
        for row in product(*[[''.join(t) for a in range(len(g)+1) for t in product('01',repeat=a)] for g in G]):
            if n-sum(map(len,row))>e:continue
            for w in W:
                if sum(min(sum(w[i]!=x for i,x in zip(ix,z)) for ix in combinations(g,len(z))) for z,g in zip(row,G))<=f:
                    M.setdefault(row,set()).add(w)
        T.append(M)
    @lru_cache(None)
    def trees(weights0):
        if len(weights0)==1:return 0
        return min(trees(tuple(weights0[i] for i in a))+trees(tuple(w for j,w in enumerate(weights0) if j not in a))
                   +sum(w*costs[int(i not in a)] for i,w in enumerate(weights0))
                   for k in range(1,len(weights0)) for a in combinations(range(len(weights0)),k))
    best=None
    for assignment in product(range(len(B)),repeat=len(B)):
        D={}
        for i,t in enumerate(assignment):
            for r,v in T[i].items():D.setdefault((t,r),set()).update(v)
        if max(map(len,D.values()))>cap:continue
        v=tuple(sum(w for w,t in zip(weights,assignment) if t==k) for k in sorted(set(assignment)))
        q=trees(v)
        best=q if best is None else min(best,q)
    return None if best is None else Fraction(best,sum(weights))


class Tests(unittest.TestCase):
    def test_literal(self):
        N=0
        for B,W in [([1,1,1],['000','011','101','110']),([1,1,1,1],['0000','0001','0011','1110'])]:
            for e,f,cap,cost in product((0,1),(0,1),(2,3,4),([1,3],[2,1])):
                weights=[8]+[1]*(len(B)-1)
                a=solve(B,W,e,f,weights,cap,cost)
                self.assertEqual(Fraction(*a['expected_symbol_cost']) if a['feasible'] else None,oracle(B,W,e,f,weights,cap,cost))
                if a['feasible']:
                    tags=[q['prefix'] for q in a['tags']]
                    self.assertTrue(all(not y.startswith(x) for i,x in enumerate(tags) for j,y in enumerate(tags) if i!=j))
                N+=1
        self.assertEqual(N,48)
    def test_worked(self):
        a=solve([1,1,1,1],['0000','0001','0011','1110'],1,1,[8,1,1,1],3,[1,3])
        self.assertEqual(a['expected_symbol_cost'],[13,11])
