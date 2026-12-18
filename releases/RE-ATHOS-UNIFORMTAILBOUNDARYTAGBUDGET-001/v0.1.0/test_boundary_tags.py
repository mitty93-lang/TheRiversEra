from itertools import combinations,product
from random import Random
import unittest
from boundary_tags import solve


def literal(B,W,e,f):
    layouts=[B]+[B[:i]+[B[i]+B[i+1]]+B[i+2:] for i in range(len(B)-1)]
    n=sum(B); tables=[]
    for L in layouts:
        G=[];k=0
        for w in L:G.append(range(k,k+w));k+=w
        T={}
        for r in product(*[[''.join(s) for i in range(len(g)+1) for s in product('01',repeat=i)] for g in G]):
            if n-sum(map(len,r))>e:continue
            for w in W:
                if sum(min(sum(w[j]!=c for j,c in zip(x,b)) for x in combinations(g,len(b))) for g,b in zip(G,r))<=f:
                    T.setdefault(r,set()).add(w)
        tables.append(T)
    def cost(assignment):
        A={}
        for i,k in enumerate(assignment):
            for r,w in tables[i].items():A.setdefault((k,r),set()).update(w)
        return max(map(len,A.values()))
    return [min(cost(z) for z in product(range(K),repeat=len(B))) for K in range(1,len(B)+1)]


class Test(unittest.TestCase):
    def test_inverse_and_tag_assignments(self):
        rng=Random(401218);count=0
        for B,e,f in product(([1,1],[1,1,1],[1,2,1],[1,1,1,1],[2,1,2]),(0,1),(0,1)):
            W=rng.sample([''.join(x) for x in product('01',repeat=sum(B))],min(4,2**sum(B)))
            actual=[x['optimal_worst_list'] for x in solve(B,W,e,f)]
            self.assertEqual(actual,literal(B,W,e,f))
            count+=len(B)
        self.assertEqual(count,60)
    def test_witness(self):
        r=solve([1,1,1,1],['0000','0001','0011','1110'],1,1)
        self.assertEqual([x['optimal_worst_list'] for x in r],[4,3,3,3])
        for x in r:
            self.assertEqual(sorted(sum((g['states'] for g in x['tag_groups']),[])),[0,1,2,3])
