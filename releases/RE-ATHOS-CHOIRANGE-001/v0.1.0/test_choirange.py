from fractions import Fraction as F
import random,unittest
from choirange import bounds
B=[(1,0,0,1),(0,1,1,0),(1,0,0,-1),(0,1,-1,0)]
def ppt(p):
    m=[[sum(w*z[2*(i//2)+(j%2)]*z[2*(j//2)+(i%2)]/2 for w,z in zip(p,B)) for j in range(4)] for i in range(4)]
    v=[]
    for z in B:
        y=[sum(x*q for x,q in zip(row,z)) for row in m];e=sum(x*q for x,q in zip(y,z))/2
        assert y==[e*q for q in z];v.append(e)
    return sum(-e for e in v if e<0)
class Test(unittest.TestCase):
    def test_independent_matrix(self):
        r=random.Random(71)
        def row():
            c=[0,*sorted(r.choices(range(11),k=3)),10]
            return [F(y-x,10) for x,y in zip(c,c[1:])]
        for _ in range(64):
            a,b=row(),row()
            def f(t):return ppt([x*(1-t)+y*t for x,y in zip(a,b)])
            l,h=bounds(a,b,F(0),F(1))
            self.assertEqual((f(l[1]),f(h[1])),(l[0],h[0]))
            g=[f(F(i,20)) for i in range(21)]
            self.assertTrue(0<=min(g)-l[0]<=F(1,20));self.assertEqual(max(g),h[0])
