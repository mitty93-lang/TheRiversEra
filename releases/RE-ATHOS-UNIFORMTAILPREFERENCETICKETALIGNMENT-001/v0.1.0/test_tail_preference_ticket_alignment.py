import unittest
from fractions import Fraction as F
from itertools import product
from tail_preference_ticket_alignment import earliest
class Exact(unittest.TestCase):
    def test_worked_cases(self):
        self.assertEqual(earliest(3,14,3,F(1,3)),15)
        self.assertIsNone(earliest(3,14,2,F(1,3)))
        self.assertEqual(earliest(3,14,3,F(3,10)),15)
        self.assertEqual(earliest(3,14,1,F(3,10)),18)
    def test_literal_start_search(self):
        for k,L,s,g in product(range(1,7),range(1,12),range(1,9),(F(1,4),F(3,10),F(1,3),F(1,2),F(1))):
            got=earliest(k,L,s,g)
            # k probes include the first occurrence of every possible residue.
            want=next((N for N in range(L,L+150) if all(F(v//k,v)>=g for v in (N+i*s for i in range(k)))),None)
            self.assertEqual(got,want)
