from fractions import Fraction as F
from itertools import product,permutations
import unittest
from tetherorder import solve
class Independent(unittest.TestCase):
    def test_all_permutations(self):
        for g in product((-2,-1,0,1,3),repeat=4):
            w=[F(j,20) for j in (1,2,3,4)]
            r=solve(dict(initial_force=4,segments=[[x,str(y)] for x,y in zip(g,w)]))
            vals=[]
            for p in permutations(range(4)):
                Q=[1+g[i]*w[i] for i in p]
                force=F(4);m=F(0)
                for j,i in enumerate(p):
                    m+=force*w[i];force*=Q[j]
                vals.append(m)
                self.assertEqual(force,F(r['minimum']['terminal_force']))
            self.assertEqual(F(r['minimum']['mass']),min(vals));self.assertEqual(F(r['maximum']['mass']),max(vals))
