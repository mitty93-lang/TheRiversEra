"""Literal row/relative-age observer for threshold flags with wrong reports and visible drops."""
import unittest
from functools import lru_cache
from itertools import combinations,permutations
from test_diagnostic_order import RAW,Y
from diagnostic_gap_flag import fixture,instrumented
from diagnostic_hybrid_flags import hybrid
from diagnostic_recall_and_telemetry import report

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

class Check(unittest.TestCase):
    def test_literal_tradeoff_counts(self):
        t,d,ttl=fixture()
        baseline=tuple(o for o in permutations(range(6)) if oracle(o,t,d,ttl,informed=True))
        self.assertEqual(len(baseline),76)
        self.assertEqual(set(baseline),{o for o in permutations(range(6)) if instrumented(o,t,d,ttl,informed=True)})
        flags=tuple((j,2) for j in (0,1,2,4))
        expected={}
        for line in (None,0,2,3,4):
            speed=tuple(0 if j==line else v for j,v in enumerate(d))
            for age in (5,6,7):
                count=[]
                for design in ((),flags):
                    n=0
                    for order in baseline:
                        v=oracle(order,t,speed,age,design)
                        self.assertEqual(v,hybrid(order,t,speed,age,design),(line,age,order,design))
                        n+=v
                    count.append(n)
                expected.setdefault(line,{})[age]=tuple(count)
        candidate=expected
        self.assertEqual(candidate[None],{5:(6,6),6:(40,40),7:(72,76)})
        self.assertEqual(candidate[3],{5:(12,12),6:(48,48),7:(72,76)})
        self.assertEqual(candidate[2][7],(74,76))
        self.assertEqual(candidate[4][7],(74,76))

    def test_fixed_reference_not_resized(self):
        t,d,ttl=fixture()
        witness=(0,2,5,4,1,3)
        flags=tuple((j,2) for j in (0,1,2,4))
        self.assertTrue(oracle(witness,t,d,ttl,informed=True))
        self.assertEqual(hybrid(witness,t,d,ttl,flags),oracle(witness,t,d,ttl,flags))
