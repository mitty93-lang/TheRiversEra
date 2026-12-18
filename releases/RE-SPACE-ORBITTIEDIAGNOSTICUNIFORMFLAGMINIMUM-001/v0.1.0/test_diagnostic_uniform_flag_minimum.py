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

from diagnostic_uniform_flag_minimum import minimum_uniform

class Check(unittest.TestCase):
    def test_independent_certificate(self):
        d,ds,ttl=fixture()
        witness=(0,2,5,4,1,3)
        good=tuple(o for o in permutations(range(6)) if oracle(o,d,ds,ttl,informed=True))
        self.assertEqual(len(good),76)
        self.assertIn(witness,good)
        def ok(order,sites,cut):
            return oracle(order,d,ds,ttl,tuple((i,cut) for i in sites))
        self.assertEqual({c:ok(witness,tuple(range(6)),c) for c in range(1,6)},{1:False,2:True,3:True,4:False,5:False})
        output={}
        for threshold,size in ((2,4),(3,5)):
            survivor=[]
            for k in range(size+1):
                for sites in combinations(range(6),k):
                    if ok(witness,sites,threshold):
                        survivor.append((k,sites))
            self.assertEqual(survivor,[(size,(0,1,2,4) if threshold==2 else (0,1,2,4,5))])
            for _,sites in survivor:
                self.assertTrue(all(ok(o,sites,threshold) for o in good))
            output[threshold]=(size,tuple(x[1] for x in survivor))
        report=minimum_uniform()
        self.assertEqual({c:report[c] for c in (2,3)},output)
        self.assertEqual({c:report[c] for c in (1,4,5)},{c:(None,()) for c in (1,4,5)})

    def test_same_four_sites_different_uniform_thresholds(self):
        d,ds,ttl=fixture()
        w=(0,2,5,4,1,3)
        sites=(0,1,2,4)
        self.assertTrue(hybrid(w,d,ds,ttl,tuple((j,2) for j in sites)))
        self.assertFalse(hybrid(w,d,ds,ttl,tuple((j,3) for j in sites)))
