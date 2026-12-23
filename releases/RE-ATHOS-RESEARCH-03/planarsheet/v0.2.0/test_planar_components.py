import unittest,itertools
from fractions import Fraction as F
from planar_components import solve
from test_planar_holes import rect
from test_planar_moments import rectangle
class Test(unittest.TestCase):
 def test_independent_rectangles(self):
    count=0
    for x,y,w,h in itertools.product(range(-2,3),range(-2,3),range(2,5),range(2,5)):
      rs=[rectangle(x,y,12,12),rectangle(x+1,y+1,w,h),rectangle(x+14,y+5,4,3)]
      a,mx,my,xx,yy,xy=[p-q+r for p,q,r in zip(*rs)]
      d={"unit":"cm","components":[{"outer":rect(x,y,12,12),"holes":[rect(x+1,y+1,w,h)]},{"outer":rect(x+14,y+5,4,3),"holes":[]}]}
      r=solve(d);self.assertEqual(F(r["area_exact"]),a);self.assertEqual(list(map(F,r["central_x2_y2_xy"])),[xx-mx*mx/a,yy-my*my/a,xy-mx*my/a]);count+=1
    print("Independent separated component cases:",count)
 def test_reject_contact(self):
    for x in [1,3]:
      with self.assertRaises(ValueError):solve({"unit":"cm","components":[{"outer":rect(0,0,3,3),"holes":[]},{"outer":rect(x,0,2,2),"holes":[]}]})
