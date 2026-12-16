import itertools,unittest
from servicerestore import solve
class Reference(unittest.TestCase):
    def test_every_mode_sequence(self):
        for gens in itertools.product(range(3),repeat=4):
            for end in (0,2):
                c=dict(segments=[[1,g] for g in gens],modes=[[0,0],[1,1],[2,3]],initial_j=1,capacity_j=3,terminal_j=end,charge_w=2,discharge_w=2,eta_in=1,eta_out=1)
                candidates=[]
                for x in itertools.product(range(3),repeat=4):
                    e=1
                    for g,w in zip(gens,x):
                        e=min(3,e+g-w)
                        if e<0:break
                    else:
                        if e>=end:candidates.append((-sum(c['modes'][i][1] for i in x),-e,x))
                r=solve(c)
                if not candidates:self.assertEqual(r,dict(feasible=False))
                else:
                    s,e,x=min(candidates);self.assertEqual(r,dict(feasible=True,service_score=str(-s),terminal_j=str(-e),mode_per_segment=list(x)))
    def test_infeasible_is_explicit(self):
        self.assertEqual(solve(dict(segments=[[1,0]],modes=[[2,1]],initial_j=0,capacity_j=2,terminal_j=1,charge_w=1,discharge_w=1,eta_in=1,eta_out=1)),dict(feasible=False))
