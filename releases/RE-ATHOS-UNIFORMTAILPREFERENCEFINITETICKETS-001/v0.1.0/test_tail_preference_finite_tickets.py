"""Independent weak-composition search on literal regret ranks."""
import unittest
from itertools import combinations,product
from fractions import Fraction as F
from tail_preference_finite_tickets import finite_coverage,finite_tolerance,fixture

def allocations(n,k):
    if k==1:
        yield (n,)
        return
    for x in range(n+1):
        for tail in allocations(n-x,k-1):yield (x,*tail)

def literal(modes,l,h,n,t=0,need=1):
    points={F(l),F(h)};t=F(t)
    for (a,b),(c,d) in product(modes,repeat=2):
        if b!=d:
            for v in (F(0),t):
                r=(c+v-a)/F(b-d)
                if l<=r<=h:points.add(r)
    ordered=sorted(points)
    points.update((a+b)/2 for a,b in zip(ordered,ordered[1:]))
    regrets={}
    for r in points:
        v=tuple(a+b*r for a,b in modes)
        regrets[r]=tuple(x-min(v) for x in v)
    least=None; confidence=0
    for counts in allocations(n,len(modes)):
        c=min(sum(q for q,gap in zip(counts,gs) if gap<=t) for gs in regrets.values())
        top=max(sorted(g for q,g in zip(counts,gs) for _ in range(q))[need-1] for gs in regrets.values())
        confidence=max(confidence,c)
        least=top if least is None else min(least,top)
    return F(confidence,n),least,regrets

class Exact(unittest.TestCase):
    def test_four_vs_six_tickets(self):
        menu=((0,4),(1,1),(4,0))
        self.assertEqual(finite_coverage(menu,0,4,0,4)['confidence'],F(1,4))
        self.assertEqual(finite_coverage(menu,0,4,0,6)['confidence'],F(1,3))
        self.assertEqual(finite_coverage(menu,0,4,0,2)['confidence'],0)
        self.assertEqual(finite_tolerance(menu,0,4,F(3,10),4)['tolerance'],1)
        self.assertEqual(finite_tolerance(menu,0,4,F(3,10),6)['tolerance'],0)

    def test_literal_compositions_and_rank_boundaries(self):
        menus=(fixture(),((0,4),(1,1),(4,0)),((2,4),(3,3),(4,1),(7,0)))
        for modes,(lo,hi),n,goal in product(menus,((0,4),(1,2),(F(1,3),F(7,3))),(1,2,4,6),(F(1,3),F(1,2),F(2,3))):
            e=next(k for k in range(1,n+1) if F(k,n)>=goal)
            tol=F(1,4)
            c,d,rows=literal(modes,lo,hi,n,tol,e)
            actual=finite_coverage(modes,lo,hi,tol,n)
            self.assertEqual(actual['confidence'],c)
            counts=dict(actual['allocation'])
            self.assertEqual(sum(counts.values()),n)
            self.assertEqual(min(sum(counts.get(m,0) for m,g in zip(modes,gs) if g<=tol) for gs in rows.values()),c*n)
            self.assertEqual(finite_tolerance(modes,lo,hi,goal,n)['tolerance'],d)
