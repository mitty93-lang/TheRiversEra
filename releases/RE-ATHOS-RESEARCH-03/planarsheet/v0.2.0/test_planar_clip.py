import unittest,itertools
from fractions import Fraction as F
from planar_clip import solve
from test_planar_holes import rect
class Test(unittest.TestCase):
 def test_independent_rectangle_intersections(self):
    count=0
    for x,y,w,h,i,j in itertools.product(range(-2,3),range(-1,2),range(1,4),range(1,4),range(-2,4),range(-1,4)):
      d={"polygon":{"unit":"cm","vertices":rect(x,y,w,h)},"halfplanes":[["1","0",str(i)],["0","-1",str(-j)]]};r=solve(d)
      a=max(0,min(x+w,i)-x);b=max(0,y+h-max(y,j));self.assertEqual(F(r["area_exact"]),a*b)
      if a*b:self.assertEqual(list(map(F,r["centroid_exact"])),[F(x)+F(a,2),F(y+h)-F(b,2)])
      else:self.assertIsNone(r["centroid_exact"])
      count+=1
    print("Independent rectangle clip cases:",count)
 def test_triangle(self):
    d={"polygon":{"unit":"cm","vertices":rect(0,0,4,4)},"halfplanes":[["1","1","3"]]};r=solve(d);self.assertEqual(r["area_exact"],"9/2");self.assertEqual(r["centroid_exact"],["1","1"])
 def test_boundary(self):
    d={"polygon":{"unit":"cm","vertices":rect(0,0,4,4)},"halfplanes":[["1","0","0"]]};r=solve(d);self.assertEqual(r["dimension"],"boundary-only");self.assertEqual(r["area_exact"],"0")
