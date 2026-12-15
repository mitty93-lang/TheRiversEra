import itertools,unittest
from fractions import Fraction as F
from reservereturn import solve
class Reserve(unittest.TestCase):
    def test_independent_integer_trajectory(self):
        for g in itertools.product((0,1,2),repeat=3):
            if sum(g)<3:continue
            for e in range(7):
                for emergency in (0,1):
                    c=dict(orbital=dict(segments=[[1,x] for x in g],capacity_j=6,reserve_j=0,charge_w=2,discharge_w=2,eta_charge=1,eta_discharge=1,trial_w=1),post_event_usable_j=e,emergency_w=emergency,recovery_cycles=3)
                    for row in solve(c):
                        phase=row['start_phase']
                        def check(x,k):
                            for j in range(24):
                                x=min(6,x+g[(k+j)%3]-1)
                                if x<0:return False
                            return True
                        self.assertEqual(F(row['minimum_immediately_sustainable_j']),min(x for x in range(7) if check(x,phase)))
                        x=e;ready=failed=None
                        for j in range(10):
                            if check(x,(phase+j)%3):ready=str(j);break
                            if j==9:break
                            x=min(6,x+g[(phase+j)%3]-emergency)
                            if x<0:failed=str(j);break
                        self.assertEqual((row['first_ready_seconds'],row['first_failure_seconds']),(ready,failed))
