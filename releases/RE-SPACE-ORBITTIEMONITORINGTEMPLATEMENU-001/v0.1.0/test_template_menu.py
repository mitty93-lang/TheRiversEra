from itertools import product
from random import Random
import unittest
from template_menu import solve


def brute_actual(prices,K):
    result=float('inf')
    for assigned in product(range(K),repeat=len(prices)):
        # Simulate actual bills on every start; the tie stays down to the end.
        bill=[sum(prices[i] for i in range(j,len(prices)) if assigned[i]==g) for j,g in enumerate(assigned)]
        result=min(result,max(bill))
    return result


def literal_receipts(P,r):
    n=len(P); templates=[set(t["armed_slots"]) for t in r["templates"]]
    lookup={j:i for i,t in enumerate(r["templates"]) for j in t["starts"]}
    scenarios=[(-1,-1)]+[(j,t) for j in range(n) for t in (j,n)]
    full=[() for _ in scenarios];observed=[() for _ in scenarios];bills=[0 for _ in scenarios]
    for t in range(n+1):
        for i,(j,k) in enumerate(scenarios):
            down=0<=j<=t<n;mark=k==t; paid=down and t in templates[lookup[j]]
            if paid:bills[i]+=P[t]
            full[i]+=(down,mark),
            observed[i]+=(down,mark if not down or paid else None),
        assert all((full[i]==full[j])==(observed[i]==observed[j]) for i in range(len(full)) for j in range(i))
    assert max(bills)==r["worst_actual_cost"]


class Tests(unittest.TestCase):
    def test_independent_assignments_and_all_receipts(self):
        r=Random(22201217);count=0
        for n in range(2,8):
            for _ in range(9):
                P=[r.randrange(1,8) for _ in range(n)]
                K=r.randrange(1,min(4,n)+1)
                a=solve(P,K)
                self.assertEqual(a['worst_actual_cost'],brute_actual(P,K))
                literal_receipts(P,a);count+=1
        self.assertEqual(count,54)

    def test_worked(self):
        P=[8,7,6,5]
        self.assertEqual([solve(P,j)['worst_actual_cost'] for j in (1,2,3,4)],[26,13,11,8])
        self.assertEqual(solve([1]*8,3)['worst_actual_cost'],3)
        with self.assertRaises(ValueError):solve(P,False)

if __name__=='__main__':unittest.main()
