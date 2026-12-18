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

from diagnostic_flag_calibration import designs,survey

class Exact(unittest.TestCase):
    def test_minimum_change_search(self):
        gaps,ds,ttl=fixture()
        witness=(0,2,5,4,1,3)
        eligible=[]
        for o in permutations(range(6)):
            lit=oracle(o,gaps,ds,ttl,informed=True)
            self.assertEqual(lit,instrumented(o,gaps,ds,ttl,informed=True))
            if lit: eligible.append(o)
        self.assertEqual(len(eligible),76)
        banks=tuple(designs())
        self.assertEqual(len(set(banks)),135)
        found=[]
        for design in banks:
            expected=oracle(witness,gaps,ds,ttl,design)
            self.assertEqual(expected,hybrid(witness,gaps,ds,ttl,design))
            if expected: found.append(design)
        self.assertEqual(found,[((0,3),(1,2),(2,3),(4,3))])
        for order in eligible:
            self.assertTrue(oracle(order,gaps,ds,ttl,found[0]))
            self.assertTrue(hybrid(order,gaps,ds,ttl,found[0]))
        for cut,number in [(2,76),(3,76),(4,72)]:
            sites=tuple((j,cut) for j in range(6))
            total=0
            for order in eligible:
                v=oracle(order,gaps,ds,ttl,sites)
                self.assertEqual(v,hybrid(order,gaps,ds,ttl,sites))
                total+=v
            self.assertEqual(total,number)
    def test_operational_report(self):
        partial,complete,all_six=survey()
        self.assertEqual(partial,complete)
        self.assertEqual(all_six,{2:76,3:76,4:72})
