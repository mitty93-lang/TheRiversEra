import unittest
from itertools import product, combinations
from main import solve


def simulate(budget, steps):
    result = []
    bound = sum(d for _,d,_,_,_ in steps) + max(f for _,_,f,_,_ in steps)
    for b in range(budget+1):
        subsets = [s for k in range(len(steps)+1) for s in combinations(range(len(steps)),k) if sum(steps[i][3] for i in s)<=b]
        def survives(initial, capacity):
            for lost in subsets:
                energy = initial
                for i,(supply, demand, floor, weight, residual) in enumerate(steps):
                    energy += residual if i in lost else supply
                    energy = min(capacity,energy-demand)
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
            steps = [list(values[i:i+2])+[(i//2)%3, 1+(i//2)%2,values[i]//2] for i in range(0,8,2)]
            self.assertEqual(solve([2,steps]), simulate(2,steps))
