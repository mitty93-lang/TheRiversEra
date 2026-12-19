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








from diagnostic_phase_pair_erased_confirmation import report
from diagnostic_phase_pair_survival import PAIRS
from itertools import product
class Exact(unittest.TestCase):
 def test_literal_bad_answers(self):
  t,d,h=fixture()
  ref=[o for o in permutations(range(6)) if oracle(o,t,d,h,informed=True)]
  self.assertEqual(len(ref),76)
  flags=((0,2),(1,2),(2,2),(4,2))
  configs=set(PAIRS)|{(j,) for p in PAIRS for j in p}
  truth={}
  for p in configs:
   altered=[]
   for row in t:
    row=list(row)
    for j in p:
     if row[j]>1:row[j]-=1
    altered.append(tuple(row))
   for o in ref:truth[o,p]=oracle(o,tuple(altered),d,6,flags)
  out=report()
  for p in PAIRS:
   for seq,x in out[p].items():
    compatible={}
    for cfg in (p,(p[0],),(p[1],)):
     tests=(p[0] in cfg,p[1] in cfg,len(cfg)==2)
     actual=[int(tests[j]) for j in seq]
     for j in range(-1,len(seq)):
      delivered=actual[:]
      if j>=0:delivered[j]=1-delivered[j]
      for e in range(-1,len(seq)):
       if e==j and j>=0:continue
       received=delivered[:]
       if e>=0:received[e]=None
       compatible.setdefault(tuple(received),[]).append(cfg)
    lit=min(sum(all(truth[o,cfg] for cfg in world) for o in ref) for world in compatible.values())
    self.assertEqual(x,lit)
  for p,wanted in zip(PAIRS,((40,46),(54,60),(40,48))):
   self.assertEqual(tuple(max(v for seq,v in out[p].items() if len(seq)==n) for n in (3,4)),wanted)
   self.assertEqual({seq for seq,v in out[p].items() if v==wanted[-1]},set(product((0,1),repeat=4)))
