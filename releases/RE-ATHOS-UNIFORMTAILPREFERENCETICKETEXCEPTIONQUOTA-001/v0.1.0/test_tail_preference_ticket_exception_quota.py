import unittest
from itertools import product
from fractions import Fraction as F
from tail_preference_ticket_exception_quota import earliest_increments,earliest_with_quota
class Exact(unittest.TestCase):
 def test_one_vs_two_exceptions(self):
    self.assertEqual(earliest_with_quota(3,14,(3,),1,1,F(3,10)),15)
    self.assertEqual(earliest_with_quota(3,14,(3,),1,2,F(3,10)),18)
    self.assertIsNone(earliest_with_quota(3,14,(3,),1,1,F(1,3)))
 def test_literal_forward_reachability(self):
    for k,regular,x,cap in product(range(1,8),((2,),(3,),(2,5)),(1,4),(0,1,2,3)):
        B=k*(cap+1)*max(*regular,x)
        states=[set() for _ in range(B+1)];states[0].add(0)
        for i,s in enumerate(states):
            for used in s:
                for d in regular:
                    if i+d<=B:states[i+d].add(used)
                if used<cap and i+x<=B:states[i+x].add(used+1)
        reachable=[i for i,s in enumerate(states) if s]
        first={}
        for d in reachable:first.setdefault(d%k,d)
        self.assertEqual(earliest_increments(k,regular,x,cap),tuple(sorted(first.values())))
        for L,g in product((1,14),(F(1,4),F(3,10),F(1,3),F(1))):
            want=next((b for b in range(L,L+120) if all(F((b+d)//k,b+d)>=g for d in reachable)),None)
            self.assertEqual(earliest_with_quota(k,L,regular,x,cap,g),want)
