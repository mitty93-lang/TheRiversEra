"""Enumerate every depth-two plan, then charge actual reachable paths."""
import unittest
from fractions import Fraction as F
from functools import lru_cache
from itertools import product,combinations
from tail_preference_portfolio import readied_portfolio,fixture

def brute(menu,costs,e):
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
    return {k:tuple(min(v for d,v,used in all_values if d<=budget and len(used)<=k) for budget in range(4)) for k in (1,2,3)}


class Exact(unittest.TestCase):
    def test_continued_benchmark(self):
        a=fixture();b=fixture(F(1,40))
        self.assertEqual(tuple(a[j][3][0] for j in (1,2,3)),(1,F(1,5),0))
        self.assertEqual(tuple(b[j][3][0] for j in (1,2,3)),(1,F(13,50),F(3,50)))

    def test_exhaustive_compatible_leaves(self):
        m0={"steady":(8,8),"middle":(3,9),"spiky":(0,10)}
        m1={"smooth":(7,7),"pulse":(1,8),"bridge":(4,7)}
        q0={F(3,8):(3,1),F(1,2):(2,2),F(7,12):(2,2)}
        q1={F(3,8):(3,3),F(1,2):(2,2),F(7,12):(2,2)}
        law=((F(7,10),F(7,10)),(F(3,10),F(3,10)))
        for m,q,e in product((m0,m1),(q0,q1),(F(0),F(1,40))):
            exact=brute(m,q,e)
            for k in (1,2,3):
                got=readied_portfolio(m,law,q,3,k,epsilon=e)
                self.assertEqual(tuple(v for v,_,_,_ in got),exact[k])
                for v,size,armed,tree in got:
                    self.assertLessEqual(size,k)
                    self.assertEqual(size,len(armed))
