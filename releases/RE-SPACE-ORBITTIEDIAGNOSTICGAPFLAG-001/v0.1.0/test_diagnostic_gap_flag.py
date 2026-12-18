"""Literal calendar rows and per-scenario relative ages, separate from production masks."""
from functools import lru_cache
from itertools import permutations
import unittest
from test_diagnostic_order import RAW,Y
from diagnostic_gap_flag import instrumented,fixture

def literal(order,schedules,latency,ttl,position=None,cut=0,informed=False):
    @lru_cache(None)
    def valid(rows,active,p,ages,k,r):
        if len({Y[w] for w in rows})==1:return True
        if not k:return False
        def scan(choices,bank):
            aged=tuple((q,tuple(a+schedules[i][p] for a,i in zip(v,active))) for q,v in bank)
            groups={}
            for column,i in enumerate(active):
                g=None
                if p==position:
                    z=schedules[i][p]
                    g=z if cut==0 else z>=cut
                groups.setdefault(g,[]).append(column)
            return all(valid(rows2,tuple(active[c] for c in cols),p+1,tuple((j,tuple(a[c] for c in cols)) for j,a in aged),left,r)
                       for rows2,left in choices for cols in groups.values())
        def responses(q):return tuple(tuple(w for w in rows if RAW[w][order[q]]==bit) for bit in "01")
        if p<len(order):
            if scan(((rows,k),),ages+((p,(0,)*len(active)),)):return True
            parts=responses(p)
            if all(parts) and scan(tuple((z,k-1) for z in parts),ages):return True
        if r:
            for j,current in ages:
                duration=latency[order[j]]
                if max(current)+duration>ttl:continue
                parts=responses(j)
                ticked=tuple((q,tuple(a+duration for a in v)) for q,v in ages if q!=j)
                if all(parts) and all(valid(b,active,p,ticked,k-1,r-1) for b in parts):return True
        return False
    rows=tuple(range(len(Y)))
    if informed:return all(valid(rows,(i,),0,(),3,2) for i in range(len(schedules)))
    return valid(rows,tuple(range(len(schedules))),0,(),3,2)


class Check(unittest.TestCase):
    def test_all_positions_and_thresholds(self):
        timings,service,ttl=fixture()
        truth=[]
        for o in permutations(range(6)):
            a=instrumented(o,timings,service,ttl,informed=True)
            self.assertEqual(a,literal(o,timings,service,ttl,informed=True),o)
            if a:truth.append(o)
        self.assertEqual(len(truth),76)
        blind=[]
        for o in truth:
            v=instrumented(o,timings,service,ttl)
            self.assertEqual(v,literal(o,timings,service,ttl),o)
            if v:blind.append(o)
        self.assertEqual(len(blind),72)
        expected=((76,76,76,76),(76,76,72,72),(76,76,76,76),
                  (72,72,72,72),(76,76,76,72),(72,72,72,72))
        for p,ex in enumerate(expected):
            row=[]
            for c in (0,2,3,4):
                score=0
                for o in truth:
                    a=instrumented(o,timings,service,ttl,((p,c),))
                    self.assertEqual(a,literal(o,timings,service,ttl,p,c),(p,c,o))
                    score+=a
                row.append(score)
            self.assertEqual(tuple(row),ex)

    def test_simple_flag_witness(self):
        timings,service,ttl=fixture()
        order=(0,2,5,4,1,3)
        self.assertFalse(instrumented(order,timings,service,ttl))
        self.assertTrue(instrumented(order,timings,service,ttl,((0,4),)))
        self.assertEqual(instrumented(order,timings,service,ttl,((0,4),)),literal(order,timings,service,ttl,0,4))
