from itertools import combinations
from random import Random
import unittest
from cyclic_menu import solve


def arcs(n,cuts):
    return [[j%n for j in range(a,b)] for a,b in zip(cuts,(*cuts[1:],cuts[0]+n))]


def replay(P,G):
    n=len(P);A=[(-1,-1)]+[(j,k) for j in range(n) for k in (j,n)]
    M={j:g for g in G for j in g}; O=[() for _ in A];F=O[:]; bills=[0]*len(A)
    for t in range(n+1):
        for i,(j,k) in enumerate(A):
            d=0<=j<=t<n; w=t==k; buy=d and t in M[j]
            if buy:bills[i]+=P[t]
            F[i]+=(d,w),
            O[i]+=(d,w if buy or not d else None),
        assert all((F[i]==F[j])==(O[i]==O[j]) for i in range(len(A)) for j in range(i))
    return max(bills)


class Tests(unittest.TestCase):
    def test_all_circular_cuts(self):
        R=Random(23201217);checks=0
        for n in range(2,9):
            for _ in range(8):
                p=[R.randrange(1,10) for _ in range(n)];K=R.randrange(1,n+1)
                options=[]
                for cuts in combinations(range(n),K):
                    B=arcs(n,cuts)
                    options.append(max(sum(p[i] for i in z) for z in B));checks+=1
                r=solve(p,K)
                self.assertEqual(min(options),r["cyclic_worst_cost"])
                self.assertEqual(replay(p,[s["armed_slots"] for s in r["schedule"]]),min(options))
        print(f"56 literal policy replays, {checks} circular cut sets")
    def test_seam_cost(self):
        r=solve([4,4,1,1],2)
        self.assertEqual((r['linear_worst_cost'],r['cyclic_worst_cost']),(6,5))
        self.assertTrue(any([3,0]==s['armed_slots'] for s in r['schedule']))
        self.assertEqual(solve([2,9,1],1)['cyclic_worst_cost'],12)

if __name__=='__main__':unittest.main()
