from itertools import product
from fractions import Fraction as F
import unittest
from tail_preference_ticket_rest_rounding import closed_offsets,profile,survives
from tail_preference_ticket_rest_placement import earliest_increments
from tail_preference_ticket_rest_budget import frontier
class Rounding(unittest.TestCase):
 def test_archived_state_graph(self):
  for k,s,e,cap,rest in product(range(2,8),range(1,6),range(1,4),range(1,4),(0,1,2,4,5)):
   v=tuple((rest+i)%6 for i in range(cap))
   self.assertEqual(closed_offsets(k,s,e,v),earliest_increments(k,(s,),e,v))
 def test_literal_event_counts_and_split(self):
  for k,s,e,a,b in product((2,3,4,5),(2,3,4),(1,2),(0,1,4),(0,2,4)):
   best={}
   for n0,n1,n2,n3 in product(range(k+3),repeat=4):
    hist=[n0*s,n0*s+e+n1*s]
    if n1*s>=a:hist.append(hist[-1]+e+n2*s)
    if n1*s>=a and n2*s>=b:hist.append(hist[-1]+e+n3*s)
    for d in hist:best[d%k]=min(d,best.get(d%k,d))
   self.assertEqual(closed_offsets(k,s,e,(a,b,0)),tuple(sorted(best.values())))
  rows=profile(4,4,1,4)
  ans=[next(n for n in range(6,40) if survives(4,n,v,F(9,40))) for a,b,v in rows]
  self.assertEqual(ans,[24,20,20,20,24])
  self.assertEqual(frontier(4,6,(4,),1,3,4,F(9,40))[-1],(4,20,((1,3),(2,2),(3,1))))
