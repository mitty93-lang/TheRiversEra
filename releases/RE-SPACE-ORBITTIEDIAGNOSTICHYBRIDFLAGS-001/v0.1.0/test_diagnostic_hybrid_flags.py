"""Literal row/relative-age observer for threshold flags with wrong reports and visible drops."""
import unittest
from functools import lru_cache
from itertools import combinations,permutations
from test_diagnostic_order import RAW,Y
from diagnostic_gap_flag import fixture,instrumented
from diagnostic_hybrid_flags import hybrid

def oracle(order,schedules,service,ttl,monitors=(),flips=1,erasures=1,informed=False):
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
                if max(a)+d>ttl:continue
                kept=tuple((q,tuple(x+d for x in old)) for q,old in ages if q!=j)
                halves=readings(j)
                if all(halves) and all(visit(w,poss,cursor,kept,k-1,r-1) for w in halves):return True
        return False
    rows=tuple(range(len(Y)))
    if informed:return all(visit(rows,((i,()),),0,(),3,2) for i in range(len(schedules)))
    return visit(rows,tuple((i,()) for i in range(len(schedules))),0,(),3,2)

class Exact(unittest.TestCase):
    def test_independent_timing_and_faults(self):
        gaps,ds,ttl=fixture()
        good=[]
        for order in permutations(range(6)):
            x=instrumented(order,gaps,ds,ttl,informed=True)
            self.assertEqual(x,oracle(order,gaps,ds,ttl,informed=True))
            if x: good.append(order)
        self.assertEqual(len(good),76)
        choices=(((0,3),(2,3),(4,3)),((0,3),(1,3),(2,3),(4,3)),((0,3),(1,2),(2,3),(4,3)),((0,3),(2,3),(4,3),(5,2)))
        for design,joint in zip(choices,(72,72,76,72)):
            for f,e,expected in ((0,1,76),(1,0,76),(1,1,joint)):
                n=0
                for o in good:
                    observed=hybrid(o,gaps,ds,ttl,design,f,e)
                    self.assertEqual(observed,oracle(o,gaps,ds,ttl,design,f,e),(o,design,f,e))
                    n+=observed
                self.assertEqual(n,expected)

    def test_early_threshold_changes_witness(self):
        gaps,ds,ttl=fixture()
        o=(0,2,5,4,1,3)
        self.assertTrue(hybrid(o,gaps,ds,ttl,((0,3),(1,2),(2,3),(4,3))))
        self.assertFalse(hybrid(o,gaps,ds,ttl,((0,3),(1,3),(2,3),(4,3))))
