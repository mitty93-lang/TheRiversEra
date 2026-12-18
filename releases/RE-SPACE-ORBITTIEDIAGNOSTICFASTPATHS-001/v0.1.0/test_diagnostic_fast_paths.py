"""Independent literal direct jumps. Set ORBITTIE_FULL_MATRIX=1 for all pairs/orders."""
import os
import unittest
from itertools import permutations,combinations
from functools import lru_cache
from test_diagnostic_order import RAW,Y
from diagnostic_fast_paths import clock_gaps,priority_policy,two_fast

EXPECTED=(((0,1),(118,18,116)),((0,2),(65,12,62)),((0,3),(118,18,116)),((0,4),(65,12,62)),((0,5),(90,24,68)),((1,2),(130,18,124)),((1,3),(216,24,244)),((1,4),(133,18,124)),((1,5),(165,30,132)),((2,3),(133,18,124)),((2,4),(84,12,68)),((2,5),(98,24,70)),((3,4),(130,18,124)),((3,5),(165,30,132)),((4,5),(98,24,70)))
FULL={ (1,3),(1,5),(2,4) }

@lru_cache(maxsize=100000)
def direct(rows,suffix,ages,k,r,latencies):
    if len({Y[w] for w in rows})==1:return True
    if k==0:return False
    def observe(j,tail,new,left):
        a=tuple(w for w in rows if RAW[w][j]=="0")
        b=tuple(w for w in rows if RAW[w][j]=="1")
        return a and b and direct(a,tail,new,k-1,left,latencies) and direct(b,tail,new,k-1,left,latencies)
    def advance(n):
        delta=sum(g for _,g in suffix[:n])
        out=[(j,a+delta) for j,a in ages if a+delta<=4]
        out.extend((j,t) for i,(j,_) in enumerate(suffix[:n]) if (t:=sum(g for _,g in suffix[i:n]))<=4)
        return tuple(sorted(out))
    for i,(j,g) in enumerate(suffix):
        b=tuple((n,a+g) for n,a in advance(i) if a+g<=4)
        if observe(j,suffix[i+1:],b,r):return True
    if r:
        for n in range(len(suffix)+1):
            b=advance(n)
            for j,a in b:
                d=latencies[j]
                if a+d<=4:
                    q=tuple((i,t+d) for i,t in b if i!=j and t+d<=4)
                    if observe(j,suffix[n:],q,r-1):return True
    return False

class Check(unittest.TestCase):
    def test_fast_pair_matrix(self):
        full=os.getenv("ORBITTIE_FULL_MATRIX")=="1"
        orders=tuple(permutations(range(6)));comparisons=0
        for pair,target in EXPECTED:
            ds=tuple(0 if i in pair else 2 for i in range(6))
            gs=tuple(tuple(4 if i==j else 1 for i in range(6)) for j in (0,2,5))
            self.assertEqual(two_fast(pair),ds)
            self.assertEqual(tuple(clock_gaps(j) for j in (0,2,5)),gs)
            own=full or pair in FULL
            counts=[0,0,0];common=0
            for o in orders if own else orders[::20]:
                checks=tuple(bool(direct(tuple(range(10)),tuple(zip(o,g)),(),3,2,ds)) for g in gs)
                truth=tuple(priority_policy(o,g,4,ds) is not None for g in gs)
                self.assertEqual(checks,truth,(pair,o));comparisons+=3
                common+=all(truth);counts=[x+b for x,b in zip(counts,truth)]
            if own:self.assertEqual((tuple(counts),common),(target,12))
            direct.cache_clear()
        print(comparisons,"independent literal allocation/schedule/order comparisons")

    def test_selected_objectives(self):
        table=dict(EXPECTED)
        widest=min(table,key=lambda k:(-sum(table[k]),k))
        fair=tuple(k for k,v in EXPECTED if min(v)==max(map(min,table.values())))
        self.assertEqual(widest,(1,3))
        self.assertEqual(sum(table[widest]),484)
        self.assertEqual(fair,((1,5),(3,5)))
        self.assertEqual(min(table[fair[0]]),30)
