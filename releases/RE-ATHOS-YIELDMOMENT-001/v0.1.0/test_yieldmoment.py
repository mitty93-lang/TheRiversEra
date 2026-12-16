from fractions import Fraction as F
from itertools import product
import unittest
from yieldmoment import solve
class Reference(unittest.TestCase):
    def test_complete_integer_mass_quarter_grid(self):
        n=3;families={}
        for r in product(range(5),repeat=4):
            if sum(r)!=4:continue
            m=F(sum(i*w for i,w in enumerate(r)),4*n)
            q=F(sum(i*(i-1)*w for i,w in enumerate(r)),4*n*(n-1))
            for k in range(1,n+1):
                families.setdefault((m,q,k),[]).append(F(sum(r[k:]),4))
        for (m,q,k),v in families.items():
            r=solve(dict(trials=n,target=k,marginal=str(m),pair_joint=str(q)))
            got=[F(r[k]['probability']) for k in ('lower','upper')]
            self.assertLessEqual(got[0],min(v));self.assertGreaterEqual(got[1],max(v))
            for key in ('lower','upper'):
                w=[(x['successes'],F(x['weight'])) for x in r[key]['witness']]
                self.assertEqual((sum(x for i,x in w),sum(i*x for i,x in w),sum(i*(i-1)*x for i,x in w)),(1,n*m,n*(n-1)*q))
    def test_three_trial_pairwise_independence(self):
        # All moments for n=3, p=1/2, q=1/4 constrain masses to
        # (1/4-t, 3t, 3/4-3t, t), 0<=t<=1/4.
        for target,ends in [(1,('3/4','1')),(2,('1/4','3/4')),(3,('0','1/4'))]:
            r=solve(dict(trials=3,target=target,marginal='1/2',pair_joint='1/4'))
            self.assertEqual((r['lower']['probability'],r['upper']['probability']),ends)
