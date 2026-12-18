import unittest
from fractions import Fraction as F
from itertools import product
from tail_weight_switch import rank_policies,simple_fixture

def row_samples(v,law,b):
    ordered=sorted(x for x,n in zip(v,law) for _ in range(n))
    return F(sum(ordered[-b:]),b)

class TestLiteral(unittest.TestCase):
    def test_analytic_switch(self):
        p,t=simple_fixture()
        self.assertEqual([(a,b,f[0]) for a,b,f in p],[(0,F(1,6),("spiky",)),(F(1,6),1,("steady",))])
        self.assertEqual(t,((0,("spiky",),F(23,5)),(F(1,6),("spiky","steady"),5),(1,("steady",),5)))

    def test_direct_grid(self):
        for seed in range(10):
            policies={str(i):tuple(1+(seed*3+j*7+i*(2+j)+i*i*3)%9 for j in range(3)) for i in range(3)}
            stops=((0,5),(1,8),(1,8)) if seed%2 else ((0,6),(0,4),(1,8))
            laws=[x for x in product(*(range(a,b+1) for a,b in stops)) if sum(x)==10]
            bounds=tuple((F(a,10),F(b,10)) for a,b in stops)
            beta=5 if seed%2 else 7
            pieces,ties=rank_policies(policies,F(beta,10),F(1,5),bounds)
            seen={q:(w,v) for q,w,v in ties}
            for q in set(F(k,30) for k in range(31))|set(seen):
                risks={k:max((1-q)*row_samples(v,law,beta)+q*row_samples(v,law,2)
                             for law in laws) for k,v in policies.items()}
                exact=min(risks.values())
                optimal=tuple(k for k,v in sorted(risks.items()) if v==exact)
                if q in seen:
                    self.assertEqual(seen[q],(optimal,exact),(seed,q))
                else:
                    _,_,(witness,active)=next(s for s in pieces if s[0]<q<s[1])
                    self.assertEqual(witness,optimal,(seed,q))
                    for _,line in active:
                        self.assertEqual({a+b*q for a,b in line},{exact},(seed,q))
