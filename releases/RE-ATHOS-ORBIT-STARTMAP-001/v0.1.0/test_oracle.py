import unittest
from itertools import product
from main import solve


def simulate(duration, capacity, steps):
    result = []
    for start in range(len(steps)-duration+1):
        minimum = None
        for initial in range(capacity+1):
            energy = initial
            for i, (supply, demand) in enumerate(steps):
                if not start <= i < start+duration:
                    energy += supply
                energy = min(capacity, energy-demand)
                if energy < 0:
                    break
            else:
                minimum = initial
                break
        result.append(minimum)
    return result


class StorageTest(unittest.TestCase):
    def test_start_map(self):
        for values in product(range(3), repeat=8):
            steps = [list(values[i:i+2]) for i in range(0,8,2)]
            self.assertEqual(solve([2,3,steps]), simulate(2,3,steps))
