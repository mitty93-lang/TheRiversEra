"""Independent row oracle: jump to first observation, with no explicit pass actions."""
import unittest
from itertools import permutations
from functools import lru_cache
from test_diagnostic_order import RAW,Y
from diagnostic_freshness import fresh_policy

@lru_cache(None)
def jump(rows,remaining,old,k,r,w):
    # remaining: future diagnostic IDs, old: unactioned test IDs and age.
    if len({Y[i] for i in rows})==1:return True
    if not k:return False
    def seen(j,tail,bank,b):
        sides=tuple(tuple(i for i in rows if RAW[i][j]==x) for x in "01")
        return all(sides) and all(jump(p,tail,bank,k-1,b,w) for p in sides)
    def advance(n):
        eligible=[(j,age+n) for j,age in old if age+n<=w]
        eligible.extend((j,n-i) for i,j in enumerate(remaining[:n]) if n-i<=w)
        return tuple(sorted(eligible))
    for advance_to,j in enumerate(remaining,1):
        wait=advance(advance_to-1)
        bank=tuple((i,a+1) for i,a in wait if a<w)
        if seen(j,remaining[advance_to:],bank,r):return True
    if r:
        for n in range(len(remaining)+1):
            bank=advance(n)
            for j,_ in bank:
                if seen(j,remaining[n:],tuple((i,a) for i,a in bank if i!=j),r-1):return True
    return False

class TestShelfLife(unittest.TestCase):
    def test_all_orders_and_windows(self):
        rows=tuple(range(len(Y)))
        for r,expected in ((1,(0,0,56,176,296,376,408)),(2,(0,0,56,208,420,624,720))):
            for w,target in enumerate(expected):
                n=0
                for order in permutations(range(6)):
                    got=fresh_policy(order,3,r,w) is not None
                    self.assertEqual(got,jump(rows,order,(),3,r,w),(order,r,w))
                    n+=got
                self.assertEqual(n,target)

    def test_shortest_window_witness(self):
        order=next(o for o in permutations(range(6)) if fresh_policy(o,3,1,2))
        for i,y in enumerate(Y):
            q=fresh_policy(order,3,1,2);held=set();cursor=paid=recalls=0
            while q[0]!="plan":
                kind,j=q[:2]
                if kind=="recall":
                    self.assertIn(j,held)
                    self.assertTrue(1<=cursor-j<=2)
                    paid+=1;recalls+=1;held.remove(j)
                    q=q[2+int(RAW[i][order[j]])]
                else:
                    self.assertEqual(j,cursor);cursor+=1
                    if kind=="pass":
                        held.add(j);q=q[2]
                    else:
                        self.assertEqual(kind,"ask")
                        paid+=1;q=q[2+int(RAW[i][order[j]])]
                    held={k for k in held if cursor-k<=2}
            self.assertEqual(q,("plan",y))
            self.assertLessEqual(paid,3);self.assertLessEqual(recalls,1)
