import unittest
from itertools import product, combinations
from main import solve


def simulate(budget, floor, steps):
    result = []
    bound = floor + sum(d for _,d in steps)
    for b in range(budget+1):
        def survives(initial, capacity):
            for lost in combinations(range(len(steps)),b):
                energy = initial
                for i,(supply, demand) in enumerate(steps):
                    if i not in lost:
                        energy += supply
                    energy = min(capacity,energy-demand)
                    if energy < 0:
                        return False
                if energy < floor:
                    return False
            return True
        initial = next(s for s in range(bound+1) if survives(s,bound))
        capacity = next(c for c in range(initial,bound+1) if survives(initial,c))
        result.append([initial,capacity])
    return result


class SizingTest(unittest.TestCase):
    def test_storage(self):
        for values in product(range(3), repeat=8):
            steps = [list(values[i:i+2]) for i in range(0,8,2)]
            self.assertEqual(solve([2,1,steps]), simulate(2,1,steps))
