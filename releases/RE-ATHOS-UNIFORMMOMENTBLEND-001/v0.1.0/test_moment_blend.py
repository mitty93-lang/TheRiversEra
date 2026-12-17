from fractions import Fraction as F
from itertools import product
import unittest
from moment_blend import solve

def simplex(n,d):
    for v in product(range(d+1),repeat=n-1):
        if sum(v)<=d:yield (*v,d-sum(v))

class Independent(unittest.TestCase):
    def test_grid(self):
        # Four equally spaced unit intervals. Holding mass, first index and
        # squared index leaves one dimension with direction (-1,3,-3,1).
        # A seed on the 1/6 grid therefore has endpoints on the 1/18 grid.
        g=[[(i,i+1)] for i in range(4)]
        bins={}
        for a in simplex(4,18):
            k=(sum(i*x for i,x in enumerate(a)),sum(i*i*x for i,x in enumerate(a)))
            bins.setdefault(k,[]).append(a)
        n=0
        seeds={(sum(i*x*3 for i,x in enumerate(a)),sum(i*i*x*3 for i,x in enumerate(a))) for a in simplex(4,6)}
        for u,v in sorted(seeds):
            for t in map(F,("1/2","3/2","5/2","4")):
                p=[F(max(F(0),i+1-max(t,i))) for i in range(4)]
                e=[h*(F(max(t,i)+i+1)/2-t) if h else F(0) for i,h in enumerate(p)]
                scores=[(sum(F(x,18)*y for x,y in zip(a,p)),sum(F(x,18)*y for x,y in zip(a,e))) for a in bins[u,v]]
                ref=[max(x for x,y in scores),max(y for x,y in scores),max((y/x for x,y in scores if x),default=None)]
                z=solve(g,F(1,2)+F(u,18),F(1,3)+F(u+v,18),t)
                for label,want in zip(("probability","expected_excess","conditional_excess"),ref):
                    val=z[label]
                    self.assertEqual(F(val["value"]) if val else None,want)
                    if val:
                        w=[(a["profile"],F(a["weight"])) for a in val["mixture"]]
                        self.assertLessEqual(len(w),3)
                        self.assertEqual(sum(x for i,x in w),1)
                        self.assertEqual(sum(i*x for i,x in w),F(u,18))
                        self.assertEqual(sum(i*i*x for i,x in w),F(v,18))
                n+=1
        print(f"{n} independent exact calibration/threshold cases")
    def test_rank_and_necessity(self):
        g=[[(0,1)],[(1,2)],[(2,3)]]
        z=solve(g,"3/2","3","2")
        self.assertEqual(z["probability"]["value"],"1/3")
        self.assertEqual(len(z["probability"]["mixture"]),3)
        self.assertEqual(solve([g[0],g[0]],"1/2","1/3","0")["vertex_count"],2)
        self.assertEqual(solve(g,"3/2","1","2"),{"feasible":False})
        # Sum of two independent U(0,1), E[S²]=7/6, tail beyond 1 is 1/2.
        self.assertEqual(solve([[(0,1),(0,1)]],1,"7/6",1)["probability"]["value"],"1/2")

if __name__=="__main__":unittest.main()
