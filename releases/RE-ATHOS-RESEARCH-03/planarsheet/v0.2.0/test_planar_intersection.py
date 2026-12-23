import unittest,itertools
from fractions import Fraction as F
from planar_intersection import solve
from test_planar_holes import rect
def p(v):return {"unit":"cm","vertices":v}
class Test(unittest.TestCase):
 def test_exact_rectangle_overlap(self):
    count=0
    for x,y,w,h,i,j in itertools.product(range(-2,3),range(-1,2),range(1,4),range(1,4),range(-2,4),range(-1,4)):
      a=max(x,i);b=min(x+w,i+3);c=max(y,j);d=min(y+h,j+2);over=max(0,b-a)*max(0,d-c);u=w*h+6-over
      r=solve({"first":p(rect(x,y,w,h)),"second":p(rect(i,j,3,2)[::-1])})
      self.assertEqual(F(r["intersection_area"]),over);self.assertEqual(F(r["intersection_over_union"]),F(over,u))
      if over:self.assertEqual(list(map(F,r["intersection_centroid"])),[F(a+b,2),F(c+d,2)])
      else:self.assertIsNone(r["intersection_centroid"])
      count+=1
    print("Independent convex rectangle-pair cases:",count)
 def test_triangle(self):
    tri=[["0","0"],["4","0"],["0","4"]];r=solve({"first":p(tri),"second":p(rect(1,1,3,3))})
    self.assertEqual(r["intersection_area"],"2");self.assertEqual(r["intersection_centroid"],["5/3","5/3"])
 def test_contact(self):
    r=solve({"first":p(rect(0,0,1,1)),"second":p(rect(1,0,1,1))});self.assertEqual(r["contact"],"boundary")
