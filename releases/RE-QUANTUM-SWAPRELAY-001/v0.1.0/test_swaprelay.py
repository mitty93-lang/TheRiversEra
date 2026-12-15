import itertools,unittest
from fractions import Fraction as F
from swaprelay import solve

def bell(label,i,j):
    return (-1)**(i*(label>>1)) if j==(i^(label&1)) else 0

class Compare(unittest.TestCase):
    def test_all_projected_branches(self):
        count=0
        for x,y,z in itertools.product(range(4),repeat=3):
            u=lambda i:[int(i==j) for j in range(4)]
            r=solve(dict(first=u(x),second=u(y),readout=u(z),direct=u(0),heralds=[1,1,1,1]))['swap']
            hist=[F(0)]*4
            for m in range(4):
                raw={(a,d):sum(bell(x,a,b)*bell(y,c,d)*bell(m,b,c) for b,c in itertools.product(range(2),repeat=2)) for a,d in itertools.product(range(2),repeat=2)}
                claimed=m^z
                for k in range(4):
                    amp=sum(raw[a,d^(claimed&1)]*(-1)**(d*(claimed>>1))*bell(k,a,d) for a,d in itertools.product(range(2),repeat=2))
                    hist[k]+=F(amp**2,16);count+=1
            self.assertEqual(hist,list(map(F,r['bell_weights'])))
        self.assertEqual(count,1024)
    def test_zero_herald_withholds_conditioned_fidelity(self):
        a=[1,0,0,0]
        r=solve(dict(first=a,second=a,readout=a,direct=a,heralds=[0,1,1,1]))
        self.assertIsNone(r['swap']['conditional_teleportation_fidelity'])
