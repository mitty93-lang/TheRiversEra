"""Independent exact LP basic feasible vertices and all literal envelope knots."""
import unittest
from fractions import Fraction as F
from itertools import combinations,product
from tail_preference_rate_hedge import robust_quotes,fixture

def solve(rows,n):
    a=[list(map(F,row)) for row in rows]
    for i in range(n):
        p=next((j for j in range(i,n) if a[j][i]),None)
        if p is None:return None
        a[i],a[p]=a[p],a[i];v=a[i][i];a[i]=[x/v for x in a[i]]
        for j in range(n):
            if i!=j:
                v=a[j][i];a[j]=[x-v*y for x,y in zip(a[j],a[i])]
    return tuple(row[-1] for row in a)

def lp(modes,lo,hi):
    n=len(modes)
    knots={F(lo),F(hi)}
    for (a,b),(c,d) in combinations(modes,2):
        if b!=d:
            r=F(c-a,b-d)
            if lo<=r<=hi:knots.add(r)
    obstacles=[]
    for r in knots:
        values=tuple(a+r*b for a,b in modes);v=min(values)
        obstacles.append((*values,-1,v))
    for i in range(n):
        obstacles.append((*(-int(j==i) for j in range(n)),0,0))
    rv=[]
    for c in combinations(obstacles,n):
        x=solve([(1,)*n+(0,1),*c],n+1)
        if x is not None and all(sum(a*b for a,b in zip(row,x))<=row[-1] for row in obstacles):
            rv.append(x[-1])
    return min(rv),knots

class Exact(unittest.TestCase):
    def test_earlier_exchange_example(self):
        a=robust_quotes(fixture(),1,2);b=robust_quotes(fixture(),0,2)
        self.assertEqual((a['pure_regret'],a['mixed_regret']),(1,F(1,2)))
        self.assertEqual((b['pure_regret'],b['mixed_regret']),(1,F(3,4)))
        self.assertEqual(b['distribution'],(((2,2),F(3,4)),((5,0),F(1,4))))

    def test_independent_literal_lp(self):
        mode_sets=(fixture(),((3,0),(0,3),(1,1)),((0,4),(1,3),(2,1),(4,0)),((2,0),))
        intervals=((0,3),(1,2),(0,2),(1,1),(F(1,10),F(7,3)),(3,4),(0,0))
        for modes,(lo,hi) in product(mode_sets,intervals):
            res=robust_quotes(modes,lo,hi); v,knots=lp(modes,lo,hi)
            self.assertEqual(v,res['mixed_regret'])
            self.assertEqual(sum(w for _,w in res['distribution']),1)
            for r in knots:
                m=min(a+r*b for a,b in modes)
                val=sum(w*(a+r*b) for (a,b),w in res['distribution'])
                self.assertLessEqual(val-m,v)
