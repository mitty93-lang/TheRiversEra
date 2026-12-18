"""Literal row oracle with age-based jumps, and an elapsed-clock witness."""
import unittest
from functools import lru_cache
from itertools import permutations
from test_diagnostic_order import RAW,Y
from diagnostic_recall_service import clock_gaps,service_policy

@lru_cache(None)
def jump(rows,suffix,ages,k,r,ttl,d):
    if len({Y[i] for i in rows})==1:return True
    if k==0:return False
    def read(j,tail,retained,left):
        bins=tuple(tuple(w for w in rows if RAW[w][j]==v) for v in "01")
        return all(bins) and all(jump(a,tail,retained,k-1,left,ttl,d) for a in bins)
    def progress(n):
        delta=sum(g for _,g in suffix[:n])
        res=[(e,old+delta) for e,old in ages if old+delta<=ttl]
        for i,(j,_) in enumerate(suffix[:n]):
            age=sum(g for _,g in suffix[i:n])
            if age<=ttl:res.append((j,age))
        return tuple(sorted(res))
    for i,(j,g) in enumerate(suffix):
        new=tuple((a,b+g) for a,b in progress(i) if b+g<=ttl)
        if read(j,suffix[i+1:],new,r):return True
    if r:
        for n in range(len(suffix)+1):
            bank=progress(n)
            for j,t in bank:
                if t+d<=ttl:
                    remaining=tuple((i,a+d) for i,a in bank if i!=j and a+d<=ttl)
                    if read(j,suffix[n:],remaining,r-1):return True
    return False

class Check(unittest.TestCase):
    def test_matrix(self):
        for d,seq in enumerate(((348,36,288),(164,36,132),(56,12,56),(0,0,0))):
            for place,n in zip((0,2,5),seq):
                gaps=tuple(4 if i==place else 1 for i in range(6))
                self.assertEqual(clock_gaps(place),gaps)
                actual=0
                for o in permutations(range(6)):
                    got=service_policy(o,gaps,4,d) is not None
                    expected=jump(tuple(range(len(Y))),tuple(zip(o,gaps)),(),3,2,4,d)
                    self.assertEqual(got,expected,(d,place,o))
                    actual+=got
                self.assertEqual(actual,n)

    def test_trace_and_scaled_time(self):
        gaps=clock_gaps(0)
        o=next(o for o in permutations(range(6)) if service_policy(o,gaps,4,2))
        p=service_policy(o,gaps,4,2)
        self.assertEqual(p,service_policy(o,tuple(2*x for x in gaps),8,4))
        hits=0
        for i,y in enumerate(Y):
            t=cursor=k=r=0;stored={};q=p
            while q[0]!="plan":
                kind,j=q[:2]
                if kind=="recall":
                    self.assertIn(j,stored)
                    t+=2;r+=1
                    self.assertLessEqual(t-stored.pop(j),4)
                    hits+=1
                else:
                    self.assertEqual(j,cursor)
                    if kind=="defer":stored[j]=t
                    cursor+=1;t+=gaps[j]
                if kind=="defer":q=q[2]
                else:
                    k+=1;q=q[2+int(RAW[i][o[j]])]
                stored={j:b for j,b in stored.items() if t-b<=4}
            self.assertEqual(q,("plan",y))
            self.assertLessEqual(k,3);self.assertLessEqual(r,2)
        self.assertGreater(hits,0)
