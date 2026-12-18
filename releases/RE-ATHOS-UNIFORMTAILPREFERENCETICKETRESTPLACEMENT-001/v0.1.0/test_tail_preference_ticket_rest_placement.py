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
class Cooldown(unittest.TestCase):
    def test_literal(self):
        for k,s,e,rests in product(range(2,6),((2,),(3,),(2,4)),(1,2),((),(0,),(1,),(4,),(2,0),(0,2),(4,0,0),(0,4,0))):
            offsets=literal(k,s,e,rests)
            self.assertEqual(earliest_increments(k,s,e,rests),offsets)
            for lower,g in product((1,7,14),(F(9,10*k),F(1,k))):
                expected=next((n for n in range(lower,10*k+lower+1) if all(F((n+d)//k,n+d)>=g for d in offsets)),None)
                self.assertEqual(earliest_with_placement(k,lower,s,e,rests,g),expected)
    def test_worked(self):
        self.assertEqual(earliest_increments(3,(3,6),1,(4,0,0)),(0,1,8))
        self.assertEqual(earliest_increments(3,(3,6),1,(0,4,0)),(0,1,2))
        self.assertEqual(earliest_with_placement(3,6,(3,6),1,(4,0,0),F(3,10)),12)
        self.assertEqual(earliest_with_placement(3,6,(3,6),1,(0,4,0),F(3,10)),18)
