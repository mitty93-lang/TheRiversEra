"""Literal row/relative-age observer for threshold flags with wrong reports and visible drops."""
import unittest
from functools import lru_cache
from itertools import combinations,permutations
from test_diagnostic_order import RAW,Y
from diagnostic_gap_flag import fixture,instrumented
from diagnostic_selective_grace import grace_win,QUAD_WITNESSES,FIVE_WITNESSES,WINNER,report

def oracle(order,schedules,service,ttl,monitors=(),flips=1,erasures=1,informed=False,protected=()):
    thresholds=dict(monitors)
    @lru_cache(None)
    def visit(calendars,poss,cursor,ages,k,r):
        if len({Y[w] for w in calendars})==1:return True
        if not k:return False
        def readings(j):
            return tuple(tuple(w for w in calendars if RAW[w][order[j]]==b) for b in "01")
        if cursor<len(order):
            symbols=('0','1','?') if cursor in thresholds else (None,)
            def forward(rows,newbank,measure):
                for b in symbols:
                    compatible=[]
                    for col,(sc,history) in enumerate(poss):
                        gap=schedules[sc][cursor]
                        hist=history+((cursor,b),) if b is not None else history
                        if sum(x=='?' for _,x in hist)<=erasures and sum(x!='?' and int(x)!=int(schedules[sc][site]>=thresholds[site]) for site,x in hist)<=flips:
                            compatible.append((col,sc,hist,gap))
                    if compatible:
                        retained=tuple((j,tuple(v[c]+g for c,i,l,g in compatible)) for j,v in newbank)
                        remain=tuple((i,l) for c,i,l,g in compatible)
                        if not all(visit(w,remain,cursor+1,retained,k-measure,r) for w in rows):return False
                return True
            if forward((calendars,),ages+((cursor,(0,)*len(poss)),),0):return True
            halves=readings(cursor)
            if all(halves) and forward(halves,ages,1):return True
        if r:
            for j,a in ages:
                d=service[order[j]]
                if max(a)+d>ttl+int(order[j] in protected):continue
                kept=tuple((q,tuple(x+d for x in old)) for q,old in ages if q!=j)
                halves=readings(j)
                if all(halves) and all(visit(w,poss,cursor,kept,k-1,r-1) for w in halves):return True
        return False
    rows=tuple(range(len(Y)))
    if informed:return all(visit(rows,((i,()),),0,(),3,2) for i in range(len(schedules)))
    return visit(rows,tuple((i,()) for i in range(len(schedules))),0,(),3,2)






from diagnostic_phase_factorial import factorial
class Exact(unittest.TestCase):
 def test_factorial_literal(self):
  t,d,h=fixture()
  ref=[o for o in permutations(range(6)) if oracle(o,t,d,h,informed=True)]
  self.assertEqual(len(ref),76)
  flags=tuple((j,2) for j in (0,1,2,4))
  out=factorial()
  for (phase,fast),row in out.items():
   schedules=tuple(tuple(x-int(j==phase and x>1) for j,x in enumerate(cal)) for cal in t)
   service=(0,)*6 if fast else d
   sets=[{o for o in ref if oracle(o,schedules,service,6,mode,informed=known)}
         for mode,known in (((),False),(flags,False),((),True))]
   self.assertEqual(sets[0],sets[1])
   self.assertEqual(sets[1],sets[2])
   self.assertEqual(tuple(map(len,sets)),row)
  self.assertEqual(tuple(out.values()),((60,60,60),(76,76,76),(66,66,66),(70,70,70)))
