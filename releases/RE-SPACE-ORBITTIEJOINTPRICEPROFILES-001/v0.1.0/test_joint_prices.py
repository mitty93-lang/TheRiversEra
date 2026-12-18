from itertools import combinations
from random import Random
import unittest
from joint_prices import solve


def direct(P,cut):
    n=len(P[0]); G=[[i%n for i in range(a,b)] for a,b in zip(cut,(*cut[1:],cut[0]+n))]
    return max(sum(p[t] for t in A if t>=j) for p in P for A in G for j in A)


class Tests(unittest.TestCase):
    def test_exhaustive(self):
        R=Random(501218);count=0
        for n in range(2,10):
            for _ in range(8):
                C=sorted(R.sample(range(n),R.randrange(1,n+1)));K=R.randrange(1,len(C)+1)
                P=[[R.randrange(1,10) for _ in range(n)] for i in range(R.randrange(2,5))]
                Q=[[max(p[i] for p in P) for i in range(n)]]
                x=solve(P,C,K)
                for k,Z in [('joint',P),('rectangular',Q)]:
                    sets=list(combinations(C,K));count+=len(sets)
                    self.assertEqual(min(direct(Z,c) for c in sets),x[k]['peak'])
                    self.assertEqual(direct(Z,x[k]['cuts']),x[k]['peak'])
                self.assertLessEqual(x['joint']['peak'],x['rectangular']['peak'])
        print(f"64 synthetic menus / {count} literal schedule evaluations")
    def test_worked(self):
        a=solve([[5,1,5,1],[1,5,1,5]],[0,1,2,3],2)
        self.assertEqual((a['joint']['peak'],a['rectangular']['peak']),(6,10))
