"""Literal sample distribution plus independent rational line-intersection oracle."""
import unittest
from fractions import Fraction as F
from itertools import combinations,product
from tail_weight_regret import fixture,preference_decisions

def line(losses,law):
    samples=sorted((x for x,p in zip(losses,law) for _ in range(p)),reverse=True)
    a,b,c=(F(sum(samples[:n]),n) for n in (10,5,2))
    return a,b-a,c-a

def cross(a,b):
    c,x,y=a;d,u,v=b
    determinant=x*v-y*u
    if determinant:
        p=F(y*d-c*v)/determinant
        q=F(c*u-x*d)/determinant
        if p>=0 and q>=0 and p+q<=1:return p,q
    return None

def literal(menu,bounds):
    envelopes={k:set(line(v,p) for p in product(*(range(a,b+1) for a,b in bounds)) if sum(p)==10)
               for k,v in menu.items()}
    # A line below another at all three vertices can never affect a maximum.
    def corners(a):return a[0],a[0]+a[1],a[0]+a[2]
    for k,s in envelopes.items():
        envelopes[k]={a for a in s if not any(a!=b and all(x<=y for x,y in zip(corners(a),corners(b))) for b in s)}
    pts={(F(0),F(0)),(F(1),F(0)),(F(0),F(1))}
    # Each comparator's internal boundaries are sufficient for pairwise regret;
    # do not form equality lines between different plans as production does.
    for forms in envelopes.values():
        cuts=[(0,1,0),(0,0,1),(-1,1,1)]
        cuts.extend(tuple(x-y for x,y in zip(a,b)) for a,b in combinations(forms,2))
        pts.update(p for a,b in combinations(cuts,2) if (p:=cross(a,b)) is not None)
    points=tuple(pts)
    exact={k:[max(a+b*x+c*y for a,b,c in s) for x,y in points] for k,s in envelopes.items()}
    return {k:(max(v),max(x-min(vv[i] for vv in exact.values()) for i,x in enumerate(v))) for k,v in exact.items()}

class Checks(unittest.TestCase):
    def test_two_criteria_disagree(self):
        a,w=fixture()
        self.assertEqual(w,{"risk":("steady",),"regret":("spiky",)})
        self.assertEqual(a["steady"]["risk"][0],5)
        self.assertEqual(a["steady"]["regret"][0],F(11,5))
        self.assertEqual(a["spiky"]["risk"][0],7)
        self.assertEqual(a["spiky"]["regret"][0],2)

    def test_literal_intersections(self):
        for seed in range(8):
            menu={str(i):tuple(1+(seed*7+j*5+i*(j+1)+i*i*2)%12 for j in range(3)) for i in range(3)}
            boxes=((0,6),(1,6),(1,7)) if seed%2 else ((0,8),(0,7),(1,4))
            old=literal(menu,boxes)
            plans,w=preference_decisions(menu,(1,F(1,2),F(1,5)),tuple((F(a,10),F(b,10)) for a,b in boxes))
            self.assertEqual({k:(v["risk"][0],v["regret"][0]) for k,v in plans.items()},old)
            for j,kind in enumerate(("risk","regret")):
                self.assertEqual(w[kind],tuple(k for k,v in sorted(old.items()) if v[j]==min(t[j] for t in old.values())))
