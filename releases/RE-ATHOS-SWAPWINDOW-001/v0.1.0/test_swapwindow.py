import itertools,unittest
from fractions import Fraction as F
from swapwindow import case,solve
class Model(unittest.TestCase):
    def test_independent_full_probability_tree(self):
        for p,q,r,k in itertools.product([F(0),F(1,3),F(1)], [F(0),F(1,2),F(1)], [F(0),F(3,4),F(1)],range(6)):
            def branch(left,right,age,prob):
                if left and right:return prob,prob*(1+3*r**age)/4,F(0)
                if age>=k:return F(0),F(0),F(0)
                z=q if left else p
                a,b,t=branch(left,right,age+1,prob*(1-z))
                return a+prob*z,b+prob*z*(1+3*r**(age+1))/4,t+prob
            successes=weight=ticks=F(0)
            for a,b in itertools.product((False,True),repeat=2):
                w=(p if a else 1-p)*(q if b else 1-q);ticks+=w
                if a or b:
                    first,second,extra=branch(a,b,0,w);successes+=first;weight+=second;ticks+=extra
            self.assertEqual(case(p,q,r,k,F(1,2)),(ticks,successes/2,weight/2))
    def test_no_complete_pair(self):
        x=solve(dict(left=0,right=1,retention=1,swap_success=1,max_wait=3,target_fidelity='1/2'))
        self.assertIsNone(x['selected_wait'])
