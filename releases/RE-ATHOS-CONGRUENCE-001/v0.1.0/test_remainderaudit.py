from math import lcm
import random,unittest
from remainderaudit import solve
class Remainders(unittest.TestCase):
    def test_hand_calculated(self):
        self.assertEqual(solve([[2,6],[8,10],[-4,11]]),{'status':'solved','least_nonnegative':128,'period':330})
    def test_independent_enumeration(self):
        rng=random.Random(1040)
        for _ in range(480):
            rows=[(rng.randrange(-17,18),rng.randrange(1,13)) for j in range(3)]
            P=lcm(*(m for a,m in rows))
            out=[x for x in range(P) if all((x-a)%m==0 for a,m in rows)]
            q=solve(list(map(list,rows)))
            if out:self.assertEqual((out,q['least_nonnegative'],q['period']),([out[0]],out[0],P))
            else:self.assertEqual(q['status'],'inconsistent')
    def test_conflict_and_bad(self):
        self.assertEqual(solve([[0,6],[1,10]])['difference_mod_gcd'],1)
        with self.assertRaises(ValueError): solve([[1,0]])
