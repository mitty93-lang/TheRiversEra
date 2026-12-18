import unittest
from fractions import Fraction as F
from tail_preference_stable_tickets import tail_guarantee
class Exact(unittest.TestCase):
    def test_known_discontinuity(self):
        self.assertEqual(tail_guarantee(3,F(3,10)),dict(first_stable=18,last_failure=17,equality_period=None))
        self.assertEqual(tail_guarantee(3,F(1,3))['equality_period'],3)
        self.assertIsNone(tail_guarantee(3,F(2,5))['first_stable'])
    def test_literal_budget_counts(self):
        for k in range(1,10):
            for d in range(1,15):
                for n in range(1,d+1):
                    g=F(n,d); out=tail_guarantee(k,g)
                    # Literal balanced allocation over k disjoint necessary witness rates.
                    def succeeds(N):
                        total=N
                        loads=[0]*k
                        while total and total<30:
                            j=loads.index(min(loads));loads[j]+=1;total-=1
                        if total:
                            loads=[0]*k
                            for i in range(N):loads[i%k]+=1
                        return min(loads)*d>=N*n
                    if g<F(1,k) or k==1:
                        # Enumerate budgets to a conservative independent bound.
                        bound=2*d*k*k
                        fail=[N for N in range(1,bound+1) if not (N//k)*d>=N*n]
                        expected=1+max(fail,default=0)
                        self.assertEqual(out['first_stable'],expected)
                        for N in {1,k,max(1,expected-1),expected,expected+k-1}:
                            self.assertEqual(succeeds(N),(N//k)*d>=N*n)
                    else:
                        self.assertIsNone(out['first_stable'])
                        success=[N for N in range(1,3*k+1) if succeeds(N)]
                        self.assertEqual(success,[k,2*k,3*k] if g==F(1,k) else [])
