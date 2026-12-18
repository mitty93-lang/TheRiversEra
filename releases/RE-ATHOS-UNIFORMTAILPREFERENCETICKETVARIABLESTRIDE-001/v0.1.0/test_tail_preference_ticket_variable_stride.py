from fractions import Fraction as F
from itertools import product
from tail_preference_ticket_variable_stride import first_increments,earliest_variable_steps
import unittest
class Exact(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(earliest_variable_steps(3,14,(3,4),F(3,10)),15)
        self.assertEqual(earliest_variable_steps(3,14,(2,3),F(3,10)),16)
        self.assertIsNone(earliest_variable_steps(3,14,(3,4),F(1,3)))
        self.assertEqual(earliest_variable_steps(3,14,(3,6),F(1,3)),15)
    def test_literal_reachability(self):
        for k,steps in product(range(1,8),((1,),(2,3),(3,4),(3,6),(2,5,7),(7,11))):
            N=k*max(steps)
            reach={0}
            for d in range(1,N+1):
                if any(d-x in reach for x in steps):reach.add(d)
            expect={}
            for inc in sorted(reach):expect.setdefault(inc%k,inc)
            self.assertEqual(first_increments(k,steps),tuple(sorted(expect.values())))
            for L,g in product((1,8,14),(F(1,4),F(3,10),F(1,3),F(1,2),F(1))):
                ok=lambda b:all(F((b+d)//k,b+d)>=g for d in reach)
                self.assertEqual(earliest_variable_steps(k,L,steps,g),next((b for b in range(L,L+160) if ok(b)),None))
