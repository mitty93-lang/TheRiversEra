import unittest
from itertools import product
from main import solve


def survives(steps, initial, capacity):
    for lost in range(len(steps)-1):
        energy = initial
        for i, (supply, demand) in enumerate(steps):
            energy = min(capacity, energy + (0 if lost <= i < lost+2 else supply) - demand)
            if energy < 0:
                return False
    return True


class StorageTest(unittest.TestCase):
    def test_storage(self):
        for values in product(range(3), repeat=8):
            steps = [list(values[i:i+2]) for i in range(0,8,2)]
            bound = sum(x[1] for x in steps)
            initial = next(s for s in range(bound+1) if survives(steps, s, bound))
            capacity = next(c for c in range(initial,bound+1) if survives(steps, initial, c))
            self.assertEqual(solve([2,steps]), [initial, capacity])
