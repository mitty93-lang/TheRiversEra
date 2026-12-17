from itertools import combinations
from random import Random
import unittest
from permitted_cuts import solve


def replay(P,G):
    n=len(P);W=[(-1,-1)]+[(j,k) for j in range(n) for k in (j,n)]
    A={i:z for z in G for i in z};F=[() for _ in W];O=F[:];cost=[0]*len(W)
    for t in range(n+1):
        for v,(j,k) in enumerate(W):
            d=0<=j<=t<n;mark=t==k;buy=d and t in A[j]
            if buy:cost[v]+=P[t]
            F[v]+=(d,mark),
            O[v]+=(d,mark if buy or not d else None),
        assert all((F[i]==F[j])==(O[i]==O[j]) for i in range(len(W)) for j in range(i))
    return max(cost)


class Test(unittest.TestCase):
    def test_literal(self):
        R=Random(23501217);count=0
        for n in range(2,10):
            for k in range(8):
                P=[R.randrange(1,9) for _ in range(n)]
                C=sorted(R.sample(range(n),R.randrange(1,n+1)));K=R.randrange(1,len(C)+1)
                scores=[]
                for selected in combinations(C,K):
                    arcs=[[i%n for i in range(a,b)] for a,b in zip(selected,(*selected[1:],selected[0]+n))]
                    scores.append(max(sum(P[j] for j in arc) for arc in arcs))
                    count+=1
                y=solve(P,C,K)
                self.assertEqual(y['worst_cost'],min(scores))
                self.assertTrue(set(y['chosen_cuts'])<=set(C))
                self.assertEqual(replay(P,[x['armed_slots'] for x in y['templates']]),min(scores))
        print(f"64 literal schedule replays / {count} independent permitted cut choices")
    def test_one_block_and_worked(self):
        p=[4,4,1,1]
        self.assertEqual(solve(p,[0,1,2,3],2)['worst_cost'],5)
        self.assertEqual(solve(p,[0,1,2],2)['worst_cost'],6)
        self.assertEqual(solve(p,[1],1)['worst_cost'],10)
        with self.assertRaises(ValueError):solve(p,[1],2)
