"""Literal row/relative-age observer for possibly flipped threshold flags."""
import unittest
from functools import lru_cache
from itertools import combinations,permutations
from test_diagnostic_order import RAW,Y
from diagnostic_gap_flag import fixture,instrumented
from diagnostic_flag_redundancy import flagged

def oracle(order,schedules,service,ttl,positions=(),budget=1,informed=False):
    @lru_cache(None)
    def visit(calendars,poss,cursor,ages,k,r):
        if len({Y[w] for w in calendars})==1:return True
        if not k:return False
        def readings(j):
            return tuple(tuple(w for w in calendars if RAW[w][order[j]]==b) for b in "01")
        if cursor<len(order):
            symbols=(False,True) if cursor in positions else (None,)
            def forward(rows,newbank,measure):
                for b in symbols:
                    compatible=[]
                    for col,(sc,spent) in enumerate(poss):
                        gap=schedules[sc][cursor]
                        needs=b is not None and b!=(gap>=3)
                        if spent+needs<=budget:
                            compatible.append((col,sc,spent+needs,gap))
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
    if informed:return all(visit(rows,((i,0),),0,(),3,2) for i in range(len(schedules)))
    return visit(rows,tuple((i,0) for i in range(len(schedules))),0,(),3,2)

class Check(unittest.TestCase):
    def test_literal_flag_matrix(self):
        gaps,ds,ttl=fixture()
        good=[]
        for order in permutations(range(6)):
            ok=instrumented(order,gaps,ds,ttl,informed=True)
            self.assertEqual(ok,oracle(order,gaps,ds,ttl,informed=True))
            if ok:good.append(order)
        self.assertEqual(len(good),76)
        out={}
        for k in range(4):
            for sites in combinations(range(6),k):
                n=0
                for o in good:
                    result=flagged(o,gaps,ds,ttl,sites)
                    self.assertEqual(result,oracle(o,gaps,ds,ttl,sites),(o,sites))
                    n+=result
                out[sites]=n
        self.assertEqual(out,{s:(76 if s==(0,2,4) else 72) for s in out})

    def test_one_clean_or_three_redundant_flags(self):
        gaps,ds,ttl=fixture()
        o=(0,2,5,4,1,3)
        self.assertTrue(flagged(o,gaps,ds,ttl,(0,),budget=0))
        self.assertFalse(flagged(o,gaps,ds,ttl,(0,),budget=1))
        self.assertTrue(flagged(o,gaps,ds,ttl,(0,2,4),budget=1))
