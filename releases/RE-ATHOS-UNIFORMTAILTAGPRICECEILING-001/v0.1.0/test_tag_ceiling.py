import itertools, unittest
from fractions import Fraction
from functools import cache
from tag_ceiling import solve, frontier

@cache
def shapes(n):
    if n==1:return (("",),)
    return tuple(tuple("0"+v for v in a)+tuple("1"+v for v in b)
                 for k in range(1,n) for a in shapes(k) for b in shapes(n-k))

def literal(w,p,cap):
    out=[]
    for cuts in itertools.product((False,True),repeat=len(w)-1):
        ends=(0,)+tuple(i+1 for i,x in enumerate(cuts) if x)+(len(w),)
        groups=[w[a:b] for a,b in zip(ends,ends[1:])]
        if max(map(len,groups))>cap:continue
        for words in shapes(len(groups)):
            charges=[sum(p[int(z)] for z in t) for t in words]
            out.append((max(charges),Fraction(sum(sum(g)*c for g,c in zip(groups,charges)),sum(w)),words))
    return out

class Verify(unittest.TestCase):
    def test_oracle(self):
        evaluated=profiles=checks=0
        for n in range(1,6):
            for w in [tuple(range(1,n+1)),(8,)+(1,)*(n-1)]:
                for p in [(1,1),(1,3),(3,1),(2,3)]:
                    for cap in sorted({1,2,n}):
                        allowed=literal(w,p,cap); evaluated+=len(allowed); profiles+=1
                        prev=None; got=[]
                        for ceiling in range((n-1)*max(p)+1):
                            expected=min(((c,t) for m,c,t in allowed if m<=ceiling),default=None)
                            actual=solve(w,p,cap,ceiling); checks+=1
                            self.assertEqual(expected,actual)
                            if expected and (prev is None or expected[0]<prev):
                                prev=expected[0]; got.append((ceiling,*expected))
                        self.assertEqual(tuple(got),frontier(w,p,cap))
        print(f"{profiles} profiles; {evaluated} literal partition/tree pairs; {checks} budget checks.")
    def test_corner_cases(self):
        self.assertIsNone(solve((4,3),(1,3),1,2))
        self.assertEqual(solve((4,3),(1,3),2,0),(0,("",)))
        for w,p,k,c in [((0,), (1,1),1,0),((1,), (1,0),1,0),((1,), (1,1),0,0)]:
            with self.assertRaises(ValueError):solve(w,p,k,c)
