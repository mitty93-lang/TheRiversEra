"""Literal row oracle: jumps select next measurement; there are no skip actions."""
from functools import lru_cache
from itertools import permutations
from test_diagnostic_order import RAW,Y
from diagnostic_recall import recall_policy

@lru_cache(None)
def possible(worlds,suffix,deferred,left,returns):
    if len({Y[w] for w in worlds})==1: return True
    if not left: return False
    hops=[(j,suffix[i+1:],tuple(sorted(deferred+suffix[:i])),returns) for i,j in enumerate(suffix)]
    if returns:
        hops.extend((j,suffix,tuple(x for x in deferred if x!=j),returns-1) for j in deferred)
    for j,remain,bank,b in hops:
        parts=tuple(tuple(w for w in worlds if RAW[w][j]==v) for v in "01")
        if all(parts) and all(possible(s,remain,bank,left-1,b) for s in parts):return True
    return False

import unittest
class TestRecall(unittest.TestCase):
    def test_all_orders(self):
        rows=tuple(range(len(Y)))
        for k,expected in ((2,(0,0,0)),(3,(0,408,720)),(4,(720,720,720))):
            for b,target in enumerate(expected):
                n=0
                for order in permutations(range(6)):
                    actual=recall_policy(order,k,b) is not None
                    self.assertEqual(actual,possible(rows,order,(),k,b),(order,k,b))
                    n+=actual
                self.assertEqual(n,target)

    def test_witness_respects_budgets_and_order(self):
        for i,y in enumerate(Y):
            policy=recall_policy(tuple(range(6)),3,1)
            next_i=spent=recalls=0
            seen=set()
            while policy[0]!="plan":
                kind,j=policy[:2]
                self.assertNotIn(j,seen)
                seen.add(j);spent+=1
                if kind=="ask":
                    self.assertGreaterEqual(j,next_i)
                    next_i=j+1
                else:
                    self.assertLess(j,next_i)
                    recalls+=1
                policy=policy[2+int(RAW[i][j])]
            self.assertEqual(policy,("plan",y))
            self.assertLessEqual(spent,3)
            self.assertLessEqual(recalls,1)
