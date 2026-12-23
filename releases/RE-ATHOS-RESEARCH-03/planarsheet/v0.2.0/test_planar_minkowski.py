import unittest,itertools
from fractions import Fraction as F
from planar_minkowski import solve
from test_planar_holes import rect
from test_planar_moments import record
class MinkowskiTest(unittest.TestCase):
 def test_rectangles(self):
    count=0
    for x,y,w,h,i,j in itertools.product(range(-2,3),range(-1,2),range(1,4),range(1,4),range(-2,4),range(-1,4)):
        r=solve({"first":{"unit":"cm","vertices":rect(x,y,w,h)},"second":{"unit":"cm","vertices":rect(i,j,3,2)[::-1]}})
        self.assertEqual(F(r["area"]),(w+3)*(h+2))
        self.assertEqual(list(map(F,r["centroid"])),[F(x+i)+F(w+3,2),F(y+j)+F(h+2,2)])
        self.assertEqual({tuple(map(F,p)) for p in r["vertices"]},{(F(x+i),F(y+j)),(F(x+i+w+3),F(y+j)),(F(x+i+w+3),F(y+j+h+2)),(F(x+i),F(y+j+h+2))});count+=1
    print("Independent Minkowski rectangle cases:",count)
 def test_triangle(self):
    p=record([(0,0),(2,0),(0,2)]);r=solve({"first":p,"second":p});self.assertEqual(r["area"],"8");self.assertEqual(r["centroid"],["4/3","4/3"])
 def test_commutes(self):
    p=record([(0,0),(2,0),(0,2)]);q=record([(0,0),(1,0),(1,1),(0,1)])
    a=solve({"first":p,"second":q});self.assertEqual(a,solve({"first":q,"second":p}));self.assertEqual(a["area"],"7")
