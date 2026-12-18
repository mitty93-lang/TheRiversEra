"""Exhaustive enumeration of all depth-two labelled trees, independent of production DP."""
import unittest
from fractions import Fraction as F
from itertools import product,combinations
from functools import lru_cache
from tail_preference_dialogue import dialogue,fixture

def literal(menu,thresholds,e,maxdepth):
    # Fixed 7:3 law; sorted copies compute both literal tail means.
    rays={}
    for name,(a,b) in menu.items():
        z=sorted([a]*7+[b]*3,reverse=True)
        broad,rare=F(sum(z[:5]),5),F(sum(z[:2]),2)
        rays[name]=broad,rare-broad
    crossings={F(0),F(1)}
    for (a,b),(c,d) in combinations(rays.values(),2):
        if b!=d:
            q=(c-a)/(b-d)
            if 0<q<1:crossings.add(q)
    band=tuple((q-e,q+e) for q in thresholds)
    leaves=tuple(("choose",n) for n in sorted(menu))

    @lru_cache(None)
    def trees(depth):
        if depth==0:return leaves
        return leaves+tuple(("ask",k,l,r) for k in range(len(band)) for l,r in product(trees(depth-1),repeat=2))

    @lru_cache(None)
    def cost(tree,lo,hi):
        if lo>hi:return F(0)
        if tree[0]=="choose":
            name=tree[1];a,b=rays[name]
            return max((a+b*q)-min(c+d*q for c,d in rays.values())
                       for q in crossings|{lo,hi} if lo<=q<=hi)
        _,k,l,r=tree
        a,b=band[k]
        return max(cost(l,lo,min(b,hi)),cost(r,max(a,lo),hi))
    return tuple(min(cost(tree,F(0),F(1)) for tree in trees(d)) for d in range(maxdepth+1))

class Check(unittest.TestCase):
    def test_clean_thresholds(self):
        a=fixture()
        self.assertEqual(tuple(x[0] for x in a),(1,F(1,5),0))
        for i in range(1,3):self.assertEqual(a[i][1][0],"ask")

    def test_independent_complete_trees(self):
        menu={"steady":(8,8),"middle":(3,9),"spiky":(0,10)}
        other={"smooth":(7,7),"pulse":(1,8),"bridge":(4,7)}
        options=(F(3,8),F(1,2),F(7,12))
        bound=((F(7,10),F(7,10)),(F(3,10),F(3,10)))
        for m,e in product((menu,other),(F(0),F(1,40),F(1,10))):
            got=dialogue(m,bound,options,e)
            expected=literal(m,options,e,2)
            self.assertEqual(tuple(a for a,b in got),expected)
