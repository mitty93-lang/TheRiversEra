import unittest,itertools
from fractions import Fraction as F
from planar_hausdorff import solve
from test_planar_moments import record
from test_planar_holes import rect
def point_rect(x,y,i,j,w,h):
    return max(0,i-x,x-i-w)**2+max(0,j-y,y-j-h)**2
class HausdorffTest(unittest.TestCase):
 def test_independent_rectangles(self):
    count=0
    for x,y,w,h,i,j in itertools.product(range(-2,3),range(-1,2),range(1,4),range(1,4),range(-2,4),range(-1,4)):
        a=max(point_rect(u,v,i,j,3,2) for u in (x,x+w) for v in (y,y+h))
        b=max(point_rect(u,v,x,y,w,h) for u in (i,i+3) for v in (j,j+2))
        r=solve({"first":{"unit":"cm","vertices":rect(x,y,w,h)},"second":{"unit":"cm","vertices":rect(i,j,3,2)[::-1]}})
        self.assertEqual(F(r["first_to_second"]["distance_squared"]),a);self.assertEqual(F(r["second_to_first"]["distance_squared"]),b);self.assertEqual(F(r["symmetric_distance_squared"]),max(a,b));count+=1
    print("Independent rectangle Hausdorff cases:",count)
 def test_nested(self):
    a=record([(0,0),(2,0),(0,2)]);b=record([(0,0),(1,0),(0,1)])
    r=solve({"first":a,"second":b});self.assertEqual(r["first_to_second"]["distance_squared"],"1");self.assertEqual(r["second_to_first"]["distance_squared"],"0")
 def test_same(self):
    a=record([(0,0),(2,0),(0,2)]);self.assertEqual(solve({"first":a,"second":a})["symmetric_distance_squared"],"0")
