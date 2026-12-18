import unittest
from fractions import Fraction as F
from itertools import product
from tail_weight_regions import compile_map,fixture,polygon_area

def direct(v,p):
    sample=sorted((x for x,k in zip(v,p) for _ in range(k)),reverse=True)
    return tuple(F(sum(sample[:n]),n) for n in (10,5,2))

def closed_contains(poly,pt,strict=False):
    signs=[]
    for (x,y),(u,v) in zip(poly,poly[1:]+poly[:1]):
        signs.append((u-x)*(pt[1]-y)-(v-y)*(pt[0]-x))
    return (all(x>0 for x in signs) or all(x<0 for x in signs)) if strict else (all(x>=0 for x in signs) or all(x<=0 for x in signs))

class TestExactRegions(unittest.TestCase):
    def test_analytic_partition(self):
        rank,regions=fixture()
        area={w:sum(2*polygon_area(p) for p,t in regions if t==w) for p,w in regions}
        self.assertEqual(area,{("spiky",):F(38,63),("steady",):F(25,63)})
        self.assertEqual(rank((F(5,6),F(1,6))),(("spiky","steady"),5))
        self.assertEqual(rank((0,F(11,21))),(("spiky","steady"),5))

    def test_literal_triangular_grid(self):
        for seed in range(6):
            labels={str(i):tuple(1+(3*seed+7*j+i*(1+j)+3*i*i)%10 for j in range(3)) for i in range(3)}
            limits=((0,6),(0,4),(1,8)) if seed%2 else ((0,7),(1,6),(0,7))
            laws=[p for p in product(*(range(a,b+1) for a,b in limits)) if sum(p)==10]
            data={k:tuple(direct(v,p) for p in laws) for k,v in labels.items()}
            rank,regions=compile_map(labels,(1,F(1,2),F(1,5)),tuple((F(a,10),F(b,10)) for a,b in limits))
            self.assertEqual(sum(polygon_area(p) for p,_ in regions),F(1,2))
            for i in range(13):
                for j in range(13-i):
                    x,y=F(i,12),F(j,12)
                    values={k:max((1-x-y)*a+x*b+y*c for a,b,c in z) for k,z in data.items()}
                    v=min(values.values());w=tuple(k for k,n in sorted(values.items()) if n==v)
                    self.assertEqual(rank((x,y)),(w,v),(seed,i,j))
                    self.assertTrue(any(closed_contains(poly,(x,y)) for poly,_ in regions))
                    for poly,winner in regions:
                        if closed_contains(poly,(x,y),True):self.assertEqual(winner,w)
