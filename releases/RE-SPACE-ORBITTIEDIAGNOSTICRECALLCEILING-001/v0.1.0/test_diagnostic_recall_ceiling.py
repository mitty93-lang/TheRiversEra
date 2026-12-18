"""Literal row/relative-age observer for threshold flags with wrong reports and visible drops."""
import unittest
from functools import lru_cache
from itertools import combinations,permutations
from test_diagnostic_order import RAW,Y
from diagnostic_gap_flag import fixture,instrumented
from diagnostic_hybrid_flags import hybrid
from diagnostic_recall_ceiling import report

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
    def test_independent_ceiling_and_minimal_substitute(self):
        t,ds,ttl=fixture()
        ref=tuple(o for o in permutations(range(6)) if oracle(o,t,ds,ttl,informed=True))
        self.assertEqual(len(ref),76)
        self.assertEqual(set(ref),{o for o in permutations(range(6)) if instrumented(o,t,ds,ttl,informed=True)})
        def speed(group):return tuple(0 if j in group else d for j,d in enumerate(ds))
        upper={};one={}
        for age in (5,6,7):
            p=[oracle(o,t,(0,)*6,age,informed=True) for o in ref]
            self.assertEqual(p,[instrumented(o,t,(0,)*6,age,informed=True) for o in ref])
            upper[age]=sum(p)
            result=[oracle(o,t,speed((3,)),age) for o in ref]
            self.assertEqual(result,[hybrid(o,t,speed((3,)),age,()) for o in ref])
            one[age]=sum(result)
        self.assertEqual(upper,{5:12,6:48,7:76})
        self.assertEqual(one,{5:12,6:48,7:72})
        blind={}
        for k in range(3):
            for g in combinations((0,2,3,4),k):
                p=[oracle(o,t,speed(g),7) for o in ref]
                self.assertEqual(p,[hybrid(o,t,speed(g),7,()) for o in ref])
                blind[g]=sum(p)
        self.assertEqual([g for g,v in blind.items() if v==76],[(2,4)])
        self.assertEqual(blind[()],72)
        self.assertEqual(blind[(2,)],74)
        self.assertEqual(blind[(4,)],74)

    def test_reporting_baseline(self):
        t,ds,ttl=fixture();w=(0,2,5,4,1,3)
        self.assertTrue(hybrid(w,t,ds,ttl,tuple((j,2) for j in (0,1,2,4))))
        self.assertFalse(hybrid(w,t,ds,ttl,()))
