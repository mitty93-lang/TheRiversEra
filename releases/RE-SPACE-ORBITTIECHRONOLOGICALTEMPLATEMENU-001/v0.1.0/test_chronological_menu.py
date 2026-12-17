from itertools import combinations,product
from random import Random
import unittest
from chronological_menu import solve


def replay(P,groups):
    n=len(P);rows=[(-1,-1)]+[(a,k) for a in range(n) for k in (a,n)]
    mapping={i:g for g in groups for i in g}
    F=[() for _ in rows]; O=[() for _ in rows]; bill=[0]*len(rows)
    for t in range(n+1):
        for i,(a,k) in enumerate(rows):
            down=0<=a<=t<n;mark=t==k;buy=down and t in mapping[a]
            if buy:bill[i]+=P[t]
            F[i]+=(down,mark),
            O[i]+=(down,mark if buy or not down else None),
        assert all((F[i]==F[j])==(O[i]==O[j]) for i in range(len(rows)) for j in range(i))
    return max(bill)


class Tests(unittest.TestCase):
    def test_literal_boundaries(self):
        R=Random(22501217);count=0
        for n in range(2,10):
            for _ in range(7):
                P=[R.randrange(1,10) for _ in range(n)];K=R.randrange(1,n+1)
                vals=[]
                for cuts in combinations(range(1,n),K-1):
                    v=(0,*cuts,n)
                    G=[list(range(a,b)) for a,b in zip(v,v[1:])]
                    vals.append(max(sum(P[t] for t in g) for g in G))
                    count+=1
                live=solve(P,K)
                self.assertEqual(live["worst_cost"],min(vals))
                self.assertEqual(replay(P,[x["armed_slots"] for x in live["schedule"]]),min(vals))
        print(f"56 price profiles / {count} enumerated cut sets / 56 literal returned policy replays")
    def test_order_sensitive(self):
        self.assertEqual(solve([4,4,1,1],2)["worst_cost"],6)
        self.assertEqual(solve([4,1,4,1],2)["worst_cost"],5)
        p=[4,4,1,1]
        unrestricted=min(max(sum(v for v,t in zip(p,assignment) if t==a) for a in [0,1]) for assignment in product([0,1],repeat=4))
        self.assertEqual(unrestricted,5)
        with self.assertRaises(ValueError):solve(p,True)
