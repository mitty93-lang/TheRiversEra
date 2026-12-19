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








from diagnostic_phase_pair_report_threshold import threshold,report
from diagnostic_phase_pair_survival import PAIRS
from itertools import product,combinations
class Exact(unittest.TestCase):
 def test_literal_fixture(self):
  t,d,h=fixture()
  ref=[o for o in permutations(range(6)) if oracle(o,t,d,h,informed=True)]
  self.assertEqual(len(ref),76)
  flags=((0,2),(1,2),(2,2),(4,2));truth={}
  for p in set(PAIRS)|{(j,) for p in PAIRS for j in p}:
   altered=[]
   for row in t:
    row=list(row)
    for j in p:
     if row[j]>1:row[j]-=1
    altered.append(tuple(row))
   truth[p]={o for o in ref if oracle(o,tuple(altered),d,6,flags)}
  observed=report()
  for p,w in zip(PAIRS,(46,60,48)):
   a,b,c=truth[(p[0],)],truth[(p[1],)],truth[p]
   self.assertEqual(observed[p],(len(a&b&c),len(a&b),(min(len(a&c),len(b)),min(len(b&c),len(a))),min(len(a),len(b),len(c))))
   self.assertLess(len(a&b),w)
   self.assertEqual(observed[p][-2:],((w,w),w))
 def test_literal_report_balls(self):
  def ball(word,f,e):
   ans=set()
   for n in range(e+1):
    for skip in combinations(range(len(word)),n):
     visible=[i for i in range(len(word)) if i not in skip]
     for count in range(min(f,len(visible))+1):
      for wrong in combinations(visible,count):
       ans.add(tuple(None if i in skip else x^(i in wrong) for i,x in enumerate(word)))
   return ans
  for n,d,f,e in ((n,d,f,e) for n in range(8) for d in range(n+1) for f in range(3) for e in range(3)):
   self.assertEqual(not (ball((0,)*n,f,e)&ball((1,)*d+(0,)*(n-d),f,e)),d>=threshold(f,e))
