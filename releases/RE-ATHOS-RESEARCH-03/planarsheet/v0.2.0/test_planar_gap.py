import unittest,itertools
from fractions import Fraction as F
from planar_gap import solve
from test_planar_moments import record
from test_planar_holes import rect
class GapTest(unittest.TestCase):
 def test_rectangles(self):
    count=0
    for x,y,w,h,i,j in itertools.product(range(-2,3),range(-1,2),range(1,4),range(1,4),range(-2,4),range(-1,4)):
        dx=max(0,x-i-3,i-x-w);dy=max(0,y-j-2,j-y-h);expected=dx*dx+dy*dy
        r=solve({"first":{"unit":"cm","vertices":rect(x,y,w,h)},"second":{"unit":"cm","vertices":rect(i,j,3,2)[::-1]}})
        self.assertEqual(F(r["distance_squared"]),expected);count+=1
    print("Independent rectangle separation cases:",count)
 def test_rational_diagonal(self):
    a=record([(0,0),(2,0),(0,2)]);b=record([(2,2),(3,2),(2,3)])
    r=solve({"first":a,"second":b});self.assertEqual(r["distance_squared"],"2");self.assertEqual(r["first_witness"],["1","1"]);self.assertEqual(r["second_witness"],["2","2"])
    self.assertEqual(solve({"first":b,"second":a})["distance_squared"],"2")
 def test_contact(self):
    for q,kind in [(record([(1,0),(2,0),(2,1),(1,1)]),"boundary"),(record([(0,0),(1,0),(1,1),(0,1)]),"overlap")]:
        r=solve({"first":record([(0,0),(1,0),(1,1),(0,1)]),"second":q});self.assertEqual(r["distance_squared"],"0");self.assertEqual(r["contact"],kind)
