from itertools import permutations
from math import comb
import unittest
from zigzagwitness import counts,solve

class ZigzagTests(unittest.TestCase):
    def test_secantrational_reference(self):
        # EGF cos(z)*sec(z)=1; compare even-degree coefficients times n!.
        sec=[1]
        for j in range(1,17):
            sec.append(-sum(comb(2*j,2*k)*(-1)**k*sec[j-k] for k in range(1,j+1)))
        self.assertEqual(sec[:4],[1,1,5,61])
        for j in range(1,17):
            self.assertEqual(sum(counts(2*j)[-1]),sec[j])
    def test_exhaustive_order(self):
        for n in range(1,9):
            for direction in ('up','down'):
                valid=[p for p in permutations(range(1,n+1)) if all(
                    (p[i]<p[i+1]) == ((i%2==0)==(direction=='up')) for i in range(n-1))]
                for idx,p in enumerate(valid):
                    got=solve(dict(size=n,direction=direction,index=idx))
                    self.assertEqual((got['total'],tuple(got['permutation'])),(len(valid),p))
                for value in range(1,n+1):
                    self.assertEqual(got['by_first_value'][value-1],sum(p[0]==value for p in valid))
    def test_bad(self):
        for n,d,k in [(0,'up',0),(1,'up',1),(1,'up',False),(4,'up',5),(4,'x',0),(129,'down',0)]:
            with self.assertRaises(ValueError):
                solve(dict(size=n,direction=d,index=k))
