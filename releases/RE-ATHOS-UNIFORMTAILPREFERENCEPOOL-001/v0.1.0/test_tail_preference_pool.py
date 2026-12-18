"""Enumerate every depth-two plan, then charge actual reachable paths."""
import unittest
from fractions import Fraction as F
from functools import lru_cache
from itertools import product,combinations
from tail_preference_pool import pooled_frontier,fixture

def brute(menu,costs,e,prices,maxbudget):
    # This independent oracle expands each fixed 7:3 law into literal samples.
    a={k:sorted([x]*7+[y]*3,reverse=True) for k,(x,y) in menu.items()}
    forms={k:(F(sum(x[:5]),5),F(sum(x[:2]),2)-F(sum(x[:5]),5)) for k,x in a.items()}
    cuts={F(0),F(1)}
    for (x,y),(u,v) in combinations(forms.values(),2):
        if y!=v:
            t=(u-x)/(y-v)
            if 0<t<1:cuts.add(t)
    leaves=tuple(("plan",k) for k in menu)
    @lru_cache(None)
    def trees(depth):
        return leaves if depth==0 else leaves+tuple(("q",q,a,b) for q in costs for a,b in product(trees(depth-1),repeat=2))
    @lru_cache(None)
    def worst(t,lo,hi):
        if lo>hi:return 0,F(0),frozenset()
        if t[0]=="plan":
            x,y=forms[t[1]]
            return 0,max(x+y*q-min(u+v*q for u,v in forms.values()) for q in cuts|{lo,hi} if lo<=q<=hi),frozenset((t[1],))
        _,q,a,b=t;ca,cb=costs[q];w=[]
        if lo<=q+e:
            cost,value,used=worst(a,lo,min(hi,q+e));w.append((ca+cost,value,used))
        if hi>=q-e:
            cost,value,used=worst(b,max(lo,q-e),hi);w.append((cb+cost,value,used))
        return max(d for d,_,_ in w),max(v for _,v,_ in w),frozenset().union(*(k for _,_,k in w))
    all_values=tuple(worst(t,F(0),F(1)) for t in trees(2))
    return {b:min(v for d,v,used in all_values if d+sum(prices[n] for n in used)<=b) for b in range(min(prices.values()),maxbudget+1)}


class Exact(unittest.TestCase):
    def test_pooled_breakpoints(self):
        clean=fixture();ambiguous=fixture(F(1,40))
        self.assertEqual(tuple(clean[b][0] for b in (4,5,10,11)),(2,F(1,5),F(1,5),0))
        self.assertEqual(tuple(ambiguous[b][0] for b in (4,5,10,11)),(2,F(13,50),F(13,50),F(3,50)))
        self.assertEqual(clean[5][1:3],(3,2))
        self.assertEqual(clean[11][1:3],(8,3))

    def test_literal_trees(self):
        m={"steady":(8,8),"middle":(3,9),"spiky":(0,10)}
        a={F(3,8):(3,1),F(1,2):(2,2),F(7,12):(2,2)}
        f=dict(a);f[F(3,8)]=(3,3)
        law=((F(7,10),F(7,10)),(F(3,10),F(3,10)))
        for values,e,fees in product(((2,5,1),(1,1,1),(4,1,2)),(F(0),F(1,40)),(a,f)):
            prices=dict(zip(m,values))
            got=pooled_frontier(m,law,fees,prices,13,epsilon=e)
            self.assertEqual({b:x[0] for b,x in got.items()},brute(m,fees,e,prices,13))
            for b,(_,p,q,ready,_) in got.items():
                self.assertEqual(p,sum(prices[n] for n in ready))
                self.assertLessEqual(p+q,b)
            if values==(2,5,1) and not e and fees==f:
                self.assertEqual(min(b for b,x in got.items() if x[0]==0),13)
