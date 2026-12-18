from fractions import Fraction as F
from itertools import product
import unittest
from tail_preference_ticket_rest_placement import earliest_increments,earliest_with_placement
def literal(k,s,e,rests):
    cap=len(rests);rest=max(rests,default=0)
    # First visits enumerated by actual total and whole event history suffix.
    horizon=(k*(cap+1)*(rest+1)-1)*max(*s,e)
    buckets=[set() for _ in range(horizon+1)]
    buckets[0].add(())
    first={}
    for d,states in enumerate(buckets):
        if states:first.setdefault(d%k,d)
        for hist in states:
            for n in s:
                if d+n<=horizon:buckets[d+n].add(tuple(min(rest,a+n) for a in hist))
            if len(hist)<cap and (not hist or hist[-1]>=rests[len(hist)-1]) and d+e<=horizon:
                buckets[d+e].add(hist+(0,))
    return tuple(sorted(first.values()))
from tail_preference_ticket_rest_budget import frontier
class RestBudget(unittest.TestCase):
    def test_independent_enumeration(self):
        for k,s,e,b in product((2,3,4),((2,),(3,),(3,6)),(1,2),(3,4)):
            expected={}
            for a,c in product(range(b+1),repeat=2):
                if a+c>b:continue
                offsets=literal(k,s,e,(a,c,0))
                p=next(n for n in range(6,10*k+7) if all(F((n+d)//k,n+d)>=F(9,10*k) for d in offsets))
                expected.setdefault(a+c,[]).append((p,(a,c)))
            rows=[]
            for cost,options in sorted(expected.items()):
                best=min(p for p,a in options)
                rows.append((cost,best,tuple(a for p,a in options if p==best)))
            self.assertEqual(frontier(k,6,s,e,3,b,F(9,10*k)),tuple(rows))
    def test_worked(self):
        r=frontier(3,6,(3,6),1,3,4,F(3,10))
        self.assertEqual([(cost,v) for cost,v,_ in r],[(0,18),(1,15),(2,15),(3,15),(4,12)])
        self.assertEqual(r[-1][2],((4,0),))
