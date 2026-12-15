import unittest
from itertools import product
from main import solve


class DropTest(unittest.TestCase):
    def test_outages(self):
        for values in product(range(3), repeat=8):
            steps = [list(values[i:i+2]) for i in range(0,8,2)]
            required = 0
            for lost in range(3):
                energy = 0
                for i, (supply, load) in enumerate(steps):
                    energy += (0 if lost <= i < lost+2 else supply) - load
                    required = max(required, -energy)
            self.assertEqual(solve([2, steps]), required)
