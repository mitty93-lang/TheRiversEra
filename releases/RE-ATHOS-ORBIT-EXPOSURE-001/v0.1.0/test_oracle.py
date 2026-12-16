import unittest
from itertools import product
from main import solve


def simulate(initial, capacity, steps):
    result = []
    for length in range(len(steps)+1):
        successes = 0
        for start in range(len(steps)-length+1 if length else 1):
            energy = initial
            for i, (supply, demand) in enumerate(steps):
                if not start <= i < start+length:
                    energy += supply
                energy = min(capacity, energy-demand)
                if energy < 0:
                    break
            else:
                successes += 1
        result.append(successes)
    return result


class StorageTest(unittest.TestCase):
    def test_exposure(self):
        for values in product(range(3), repeat=8):
            steps = [list(values[i:i+2]) for i in range(0,8,2)]
            self.assertEqual(solve([2,3,steps]), simulate(2,3,steps))
