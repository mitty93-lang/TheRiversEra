import itertools,unittest
from fractions import Fraction as F
from recoverybound import backward,solve
class Reference(unittest.TestCase):
    def test_all_initial_states(self):
        for cap,target,q in itertools.product(range(5),range(5),itertools.product(range(-2,3),repeat=3)):
            vals=[]
            for initial in range(cap+1):
                e=initial
                for x in q:
                    e=min(cap,e+x)
                    if e<0:break
                else:
                    if e>=target:vals.append(initial)
            self.assertEqual(backward(q,cap,target),min(vals) if vals else None)
    def test_grid_boundary_against_exhaustive(self):
        for g in itertools.product(range(4),repeat=3):
            c=dict(segments=[[1,v] for v in g],initial_j=2,capacity_j=4,terminal_j=2,rating_w=4,charge_w=2,discharge_w=2,eta_in=1,eta_out=1,steps_per_w=2)
            valid=[]
            for w in map(lambda j:F(j,2),range(9)):
                e=2
                for v in g:
                    a=v-w
                    if a<-2:break
                    e=min(4,e+min(a,2))
                    if e<0:break
                else:
                    if e>=2:valid.append(w)
            self.assertEqual(solve(c)['maximum_w'],str(max(valid)) if valid else None)
