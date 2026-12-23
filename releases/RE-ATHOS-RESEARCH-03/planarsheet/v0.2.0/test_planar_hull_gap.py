import unittest,itertools
from fractions import Fraction as F
from planar_hull_gap import solve
from test_planar_moments import rectangle
from test_planar_holes import rect
class Test(unittest.TestCase):
 def test_rectangular_frames(self):
    cases=0
    for x,y,w,h in itertools.product(range(-2,3),range(-2,3),range(1,4),range(1,4)):
      z=solve({"region":{"unit":"cm","outer":rect(x,y,8,7),"holes":[rect(x+1,y+1,w,h)]},"decimal_digits":20})
      a,mx,my,xx,yy,xy=rectangle(x+1,y+1,w,h);g=z["enclosure_minus_region"]
      self.assertEqual(F(g["area"]),a);self.assertEqual(list(map(F,g["centroid"])),[mx/a,my/a]);self.assertEqual(list(map(F,g["raw_x2_y2_xy"])),[xx,yy,xy]);self.assertEqual(z["hull_boundary_interval"],["30","30"]);cases+=1
    print("Independent convex enclosure frame cases:",cases)
 def test_notch(self):
    pts=[[str(x),str(y)] for x,y in [(0,0),(4,0),(4,4),(3,4),(3,1),(1,1),(1,4),(0,4)]]
    z=solve({"region":{"unit":"cm","outer":pts,"holes":[]},"decimal_digits":30});self.assertEqual(z["enclosure_minus_region"]["area"],"6");self.assertEqual(z["enclosure_minus_region"]["centroid"],["2","5/2"])
 def test_convex(self):
    z=solve({"region":{"unit":"cm","outer":rect(0,0,2,3),"holes":[]},"decimal_digits":20});self.assertEqual(z["region_fraction"],"1");self.assertIsNone(z["enclosure_minus_region"]["centroid"])
