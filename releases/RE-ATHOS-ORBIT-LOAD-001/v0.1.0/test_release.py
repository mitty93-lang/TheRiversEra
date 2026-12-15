import itertools
import unittest
from main import solve

class ReservoirOracle(unittest.TestCase):
    def test_exhaustive(self):
        for capacity in range(5):
            for initial in range(capacity+1):
                for changes in itertools.product(range(-2,3),repeat=4):
                    valid=[]
                    for load in range(max(0,initial+changes[0])+1):
                        energy=initial
                        for change in changes:
                            energy=min(capacity,energy+change-load)
                            if energy<0: break
                        else: valid.append(load)
                    self.assertEqual(solve([capacity,initial,list(changes)]),
                                     max(valid) if valid else "impossible")
