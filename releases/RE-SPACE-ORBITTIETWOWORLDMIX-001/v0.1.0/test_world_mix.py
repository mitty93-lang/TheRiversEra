import unittest,itertools
from fractions import Fraction as F
from world_mix import optimize

def literal(p,c,cap):
    n=len(p[0]); out={}
    for flags in itertools.product((False,True),repeat=len(c)):
        S=tuple(x for x,on in zip(c,flags) if on)
        if not 1<=len(S)<=cap: continue
        bins=[[0,0] for _ in S]
        for i in range(n):
            binix=max((j for j,s in enumerate(S) if s<=i),default=len(S)-1)
            for k in (0,1):bins[binix][k]+=p[k][i]
        out[S]=tuple(max(row[k] for row in bins) for k in (0,1))
    pure=min(map(max,out.values())); mixed=F(pure)
    for a,b in itertools.combinations(out.values(),2):
        d0=a[0]-b[0];d1=a[1]-b[1]
        if d0==d1:continue
        w=F(b[1]-b[0],d0-d1)
        if 0<=w<=1:mixed=min(mixed,max(b[0]+w*d0,b[1]+w*d1))
    return pure,mixed,out
class Oracle(unittest.TestCase):
    def test_literal(self):
        schedules=worlds=0
        for n in range(2,7):
            for seed in range(9):
                p=(tuple((i**2+seed*i+3*seed)%9 for i in range(n)),
                   tuple((3*i*i+(seed+5)*i+seed**2)%11 for i in range(n)))
                for c in [tuple(range(n)),tuple(range(0,n,2))]:
                    for cap in range(1,len(c)+1):
                        a,b,out=literal(p,c,cap)
                        pure,mixed,w=optimize(p,c,cap)
                        worlds+=1;schedules+=len(out)
                        self.assertEqual((pure,mixed),(a,b))
                        self.assertEqual(sum(x for x,_ in w),1)
                        self.assertEqual(max(sum(f*out[s][k] for f,s in w) for k in (0,1)),mixed)
        print(f"{worlds} fixed menus; {schedules} literal cut selections.")
    def test_invalid(self):
        with self.assertRaises(ValueError):optimize(((1,),(1,)),(),1)
        with self.assertRaises(ValueError):optimize(((1,),(-1,)),(0,),1)
