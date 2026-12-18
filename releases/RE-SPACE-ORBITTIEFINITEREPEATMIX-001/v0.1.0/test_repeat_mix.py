import unittest,itertools
from fractions import Fraction as F
from repeat_mix import finite

def literal(prices,cuts,cap,r):
    scored={}
    n=len(prices[0])
    for mask in itertools.product((0,1),repeat=len(cuts)):
        s=tuple(x for x,i in zip(cuts,mask) if i)
        if not 1<=len(s)<=cap:continue
        bins=[[0,0] for _ in s]
        for i in range(n):
            j=max((j for j,c in enumerate(s) if c<=i),default=len(s)-1)
            for k,d in enumerate(prices):bins[j][k]+=d[i]
        scored[s]=tuple(max(x[k] for x in bins) for k in (0,1))
    best=min(max(sum(scored[s][k] for s in schedule) for k in (0,1))
             for schedule in itertools.product(scored,repeat=r))
    return F(best,r),scored

class Exact(unittest.TestCase):
    def test_literals(self):
        ncases=plans=0
        for n,seed,r,cap in itertools.product((3,4),(0,1,2,3,4),(1,2,3),(1,2,3)):
            p=(tuple((i*i+i*seed+3)%7 for i in range(n)),tuple((3*i+seed*i*i+5)%9 for i in range(n)))
            cuts=tuple(range(n))
            expected,scored=literal(p,cuts,cap,r)
            actual,totals,witness,relaxed=finite(p,cuts,cap,r)
            self.assertEqual(actual,expected)
            self.assertEqual(len(witness),r)
            self.assertEqual(totals,tuple(sum(scored[s][k] for s in witness) for k in (0,1)))
            self.assertLessEqual(relaxed,actual)
            ncases+=1;plans+=len(scored)**r
        print(f"{ncases} profiles and horizons; {plans} literal assignment sequences.")
    def test_invalid(self):
        with self.assertRaises(ValueError):finite(((1,),(0,)),(0,),1,0)
