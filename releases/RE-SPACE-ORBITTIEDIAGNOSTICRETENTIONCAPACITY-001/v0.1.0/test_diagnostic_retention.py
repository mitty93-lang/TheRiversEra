"""Literal direct-jump oracle and independent policy trace for held slots."""
from functools import lru_cache
from itertools import permutations,combinations
import unittest
from test_diagnostic_order import RAW,Y
from diagnostic_retention import retained_policy

@lru_cache(None)
def solve(rows,suffix,held,k,r,c):
    if len({Y[i] for i in rows})==1:return True
    if not k:return False
    def applies(j,tail,pool,b):
        halves=tuple(tuple(w for w in rows if RAW[w][j]==x) for x in "01")
        return all(halves) and all(solve(q,tail,pool,k-1,b,c) for q in halves)
    for i,j in enumerate(suffix):
        pool=tuple(sorted(held+suffix[:i]))
        for subset in combinations(pool,min(len(pool),c) if r else 0):
            if applies(j,suffix[i+1:],subset,r):return True
    if r:
        for j in held:
            if applies(j,suffix,tuple(x for x in held if x!=j),r-1):return True
    return False

class TestExact(unittest.TestCase):
    def test_literal_matrix(self):
        rows=tuple(range(len(Y)))
        for r,expected in ((1,(0,180,408,408,408)),(2,(0,180,552,720,720))):
            for c,target in enumerate(expected):
                n=0
                for o in permutations(range(6)):
                    got=retained_policy(o,3,r,c) is not None
                    self.assertEqual(got,solve(rows,o,(),3,r,c),(o,r,c))
                    n+=got
                self.assertEqual(n,target)

    def test_witness(self):
        o=tuple(range(6))
        for w,y in enumerate(Y):
            p=retained_policy(o,3,2,3); h=set();i=k=r=0
            while p[0]!="plan":
                action,j=p[:2]
                if action=="recall":
                    self.assertIn(j,h);h.remove(j);k+=1;r+=1
                    p=p[2+int(RAW[w][j])]
                    continue
                self.assertEqual(j,o[i]);i+=1
                if action=="ask":
                    k+=1;p=p[2+int(RAW[w][j])]
                elif action=="discard":p=p[2]
                else:
                    self.assertEqual(action,"retain")
                    if p[2] is not None:
                        self.assertIn(p[2],h);h.remove(p[2])
                    h.add(j);p=p[3]
                    self.assertLessEqual(len(h),3)
            self.assertEqual(p,("plan",y));self.assertLessEqual(k,3);self.assertLessEqual(r,2)
