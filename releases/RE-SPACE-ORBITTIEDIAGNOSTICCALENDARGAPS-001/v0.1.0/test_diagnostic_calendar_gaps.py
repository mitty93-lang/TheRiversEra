"""Independent literal rows and timestamp-based direct-jump enumeration."""
from functools import lru_cache
from itertools import permutations
import unittest
from test_diagnostic_order import RAW,Y
from diagnostic_calendar_gaps import calendar_policy,gap_calendar

@lru_cache(None)
def direct(rows,remaining,known,clock,ttl,k,r):
    if len({Y[w] for w in rows})==1:return True
    if not k:return False
    def observed(j,rest,bank,now,left):
        parts=tuple(tuple(w for w in rows if RAW[w][j]==v) for v in "01")
        bank=tuple((x,t) for x,t in bank if now-t<=ttl)
        return all(parts) and all(direct(p,rest,bank,now,ttl,k-1,left) for p in parts)
    for i,(j,_,end) in enumerate(remaining):
        passed=tuple((x,t) for x,t,e in remaining[:i])
        if observed(j,remaining[i+1:],tuple(sorted(known+passed)),end,r):return True
    if r:
        for n in range(len(remaining)+1):
            now=remaining[n-1][2] if n else clock
            bank=tuple(sorted((x,t) for x,t in known+tuple((x,t) for x,t,e in remaining[:n]) if now-t<=ttl))
            for j,t in bank:
                if observed(j,remaining[n:],tuple((x,u) for x,u in bank if x!=j),now,r-1):return True
    return False

class Exact(unittest.TestCase):
    def test_timetable_permutations(self):
        for gap,count in enumerate((348,192,36,36,144,288)):
            times=tuple(i+(3 if i>gap else 0) for i in range(7))
            self.assertEqual(gap_calendar(gap),times)
            n=0
            for order in permutations(range(6)):
                ready=calendar_policy(order,times,4) is not None
                records=tuple((o,a,b) for o,a,b in zip(order,times,times[1:]))
                self.assertEqual(ready,direct(tuple(range(10)),records,(),0,4,3,2),(gap,order))
                n+=ready
            self.assertEqual(n,count)

    def test_time_units_and_inclusive_boundary(self):
        def first(gap):
            t=gap_calendar(gap)
            return t,next(o for o in permutations(range(6)) if calendar_policy(o,t,4))
        hits=0
        for gap in range(6):
            t,o=first(gap);p=calendar_policy(o,t,4)
            self.assertEqual(p,calendar_policy(o,tuple(2*x for x in t),8))
            for i,y in enumerate(Y):
                bank=set();k=r=cursor=0;q=p
                while q[0]!="plan":
                    kind,j=q[:2]
                    if kind=="recall":
                        self.assertIn(j,bank)
                        self.assertLessEqual(t[cursor]-t[j],4)
                        hits+=t[cursor]-t[j]==4
                        bank.remove(j);r+=1
                    else:
                        self.assertEqual(j,cursor);cursor+=1
                    if kind=="defer":
                        bank.add(j);q=q[2]
                    else:
                        k+=1;q=q[2+int(RAW[i][o[j]])]
                    bank={j for j in bank if t[cursor]-t[j]<=4}
                self.assertEqual(q,("plan",y))
                self.assertLessEqual(k,3);self.assertLessEqual(r,2)
        self.assertGreater(hits,0)
