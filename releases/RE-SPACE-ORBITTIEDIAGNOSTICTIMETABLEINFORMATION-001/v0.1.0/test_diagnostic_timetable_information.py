"""Literal calendar rows and per-scenario relative ages, separate from production masks."""
from functools import lru_cache
from itertools import permutations
import unittest
from test_diagnostic_order import RAW,Y
from diagnostic_timetable_information import branches,fixture

def literal(order,schedules,latency,ttl,mode):
    @lru_cache(None)
    def valid(rows,active,p,ages,k,r):
        if len({Y[w] for w in rows})==1:return True
        if not k:return False
        def scan(choices,bank):
            aged=tuple((q,tuple(a+schedules[i][p] for a,i in zip(v,active))) for q,v in bank)
            groups={}
            for column,i in enumerate(active):
                g=schedules[i][p] if mode=="clock" else None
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
    if mode=="informed":return all(valid(rows,(i,),0,(),3,2) for i in range(len(schedules)))
    return valid(rows,tuple(range(len(schedules))),0,(),3,2)

class Check(unittest.TestCase):
    def test_all_orders_literal(self):
        for schedules,service,ttl,expected in fixture():
            hits=[0,0,0]
            for o in permutations(range(6)):
                known=branches(o,schedules,service,ttl,"informed")
                self.assertEqual(known,literal(o,schedules,service,ttl,"informed"),o)
                hits[0]+=known
                if not known:continue
                for j,mode in enumerate(("clock","blind"),1):
                    x=branches(o,schedules,service,ttl,mode)
                    self.assertEqual(x,literal(o,schedules,service,ttl,mode),(o,mode))
                    hits[j]+=x
            self.assertEqual(tuple(hits),expected)

    def test_strict_gap_if_fixture_has_one(self):
        gaps,d,ttl,expected=fixture()[-1]
        self.assertGreater(expected[0],expected[2])
        o=(0,2,5,4,1,3)
        self.assertTrue(branches(o,gaps,d,ttl,"clock"))
        self.assertFalse(branches(o,gaps,d,ttl,"blind"))
        self.assertTrue(literal(o,gaps,d,ttl,"clock"))
        self.assertFalse(literal(o,gaps,d,ttl,"blind"))
