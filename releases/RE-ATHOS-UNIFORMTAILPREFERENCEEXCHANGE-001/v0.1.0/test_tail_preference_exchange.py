"""Enumerate every depth-two plan, then charge actual reachable paths."""
import unittest
from fractions import Fraction as F
from functools import lru_cache
from itertools import product,combinations
from tail_preference_exchange import cost_modes,quote,switches,fixture

def brute(menu,costs,e,prices,target):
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
    return {(sum(prices[n] for n in used),d) for d,v,used in all_values if d<=5 and v<=target}


class Exact(unittest.TestCase):
    def test_rate_switch_and_tightened_target(self):
        modes=fixture()
        self.assertEqual(modes,((2,2),(5,0)))
        self.assertEqual(switches(modes),(F(3,2),))
        self.assertEqual(quote(modes,1),(4,((2,2),)))
        self.assertEqual(quote(modes,F(3,2)),(5,modes))
        self.assertEqual(quote(modes,2),(5,((5,0),)))
        self.assertEqual(fixture(F(1,5)),((2,2),))
        self.assertEqual(fixture(F(1,5),F(1,40)),((7,3),))
        self.assertEqual(quote(fixture(0,F(1,40)),1),(None,()))

    def test_literal_tree_costs(self):
        m={"steady":(8,8),"middle":(3,9),"spiky":(0,10)}
        q={F(3,8):(3,1),F(1,2):(2,2),F(7,12):(2,2)}
        law=((F(7,10),F(7,10)),(F(3,10),F(3,10)))
        for tariffs,e,target in product(((1,5,1),(2,5,1),(1,1,1)),(F(0),F(1,40)),(F(0),F(1,5),F(1))):
            prices=dict(zip(m,tariffs))
            modes=cost_modes(m,law,q,prices,target,5,epsilon=e)
            literal=brute(m,q,e,prices,target)
            for r in (F(0),F(1,7),F(1),F(3,2),F(2),F(8)):
                self.assertEqual(quote(modes,r)[0],min((p+r*q for p,q in literal),default=None))
            for p,q0 in modes:
                self.assertIn((p,q0),literal)
            for p,q0 in literal:
                self.assertTrue(any(a<=p and b<=q0 for a,b in modes))
