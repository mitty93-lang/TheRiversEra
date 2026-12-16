import unittest
from itertools import product
from main import solve


def simulate(budget, runlimit, steps):
    scenarios = product(*[[(0,g)]+modes for g,d,f,modes in steps])
    costs = [(sum(w for w,g in choices),[g for w,g in choices]) for choices in scenarios if '1'*(min(runlimit,len(steps))+1) not in ''.join('1' if w else '0' for w,g in choices)]
    bound = sum(d for g,d,f,m in steps)+max(f for g,d,f,m in steps)
    results=[]
    for b in range(budget+1):
        def survives(initial, capacity):
            for weight, supplies in costs:
                if weight>b:
                    continue
                energy = initial
                for supply, (_,d,f,_) in zip(supplies,steps):
                    energy = min(capacity,energy+supply-d)
                    if energy<f:
                        return False
            return True
        initial=next(i for i in range(bound+1) if survives(i,bound))
        capacity=next(c for c in range(initial,bound+1) if survives(initial,c))
        results.append([initial,capacity])
    return results


class TestModes(unittest.TestCase):
    def test_four_steps(self):
        for v in product(range(3),repeat=8):
            steps=[[v[i],v[i+1],i%3,[[1,v[i]//2],[2,0]]] for i in range(0,8,2)]
            self.assertEqual(solve([2,2,steps]),simulate(2,2,steps))
