"""Independent literal row simulation, not production recursion or masks."""
import itertools
import unittest
from functools import lru_cache
from diagnostic_order import policy, thresholds

RAW = ("100110", "000011", "000110", "000101", "111111", "100000", "111011", "010011", "101101", "110110")
Y = (0,1,2,0,0,2,0,0,0,1)
ORDERS=tuple(itertools.permutations(range(6)))

@lru_cache(None)
def contains_tree(worlds, candidates, cap, fixed):
    # A leaf succeeds exactly when one terminal action is correct for every row.
    if len({Y[w] for w in worlds}) <= 1:
        return True
    if cap == 0:
        return False
    for j,x in enumerate(candidates):
        remaining=candidates[j+1:] if fixed else candidates[:j]+candidates[j+1:]
        zero=tuple(w for w in worlds if RAW[w][x]=="0")
        one=tuple(w for w in worlds if RAW[w][x]=="1")
        if zero and one and all(contains_tree(c,remaining,cap-1,fixed) for c in (zero,one)):
            return True
    return False

class TestExact(unittest.TestCase):
    def test_thresholds_independent(self):
        allrows=tuple(range(len(Y)))
        self.assertEqual(tuple(thresholds()),((0,False,0),(1,False,0),(2,False,0),(3,True,0),(4,True,720)))
        for k in range(5):
            self.assertEqual(policy(k) is not None,contains_tree(allrows,tuple(range(6)),k,False))
            for o in ORDERS:
                self.assertEqual(policy(k,o) is not None,contains_tree(allrows,o,k,True),(k,o))
    def test_execute_adaptive_witness(self):
        for i,truth in enumerate(Y):
            p=policy(3); seen=set()
            while p[0]=="ask":
                j=p[1]
                self.assertNotIn(j,seen);seen.add(j)
                p=p[2+int(RAW[i][j])]
            self.assertEqual(p,("label",truth))
            self.assertLessEqual(len(seen),3)

if __name__=="__main__":unittest.main()
