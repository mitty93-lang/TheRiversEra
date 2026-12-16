import unittest
from itertools import product, combinations
from main import solve


def simulate(budget, capacity, steps):
    result = []
    for losses in range(budget+1):
        required = 0
        for lost in combinations(range(len(steps)), losses):
            for initial in range(capacity+1):
                energy = initial
                for i, (supply, demand) in enumerate(steps):
                    if i not in lost:
                        energy += supply
                    energy = min(capacity, energy-demand)
                    if energy < 0:
                        break
                else:
                    required = max(required, initial)
                    break
            else:
                required = None
                break
        result.append(required)
    return result


class StorageTest(unittest.TestCase):
    def test_scatter(self):
        for values in product(range(3), repeat=8):
            steps = [list(values[i:i+2]) for i in range(0,8,2)]
            self.assertEqual(solve([2,3,steps]), simulate(2,3,steps))
