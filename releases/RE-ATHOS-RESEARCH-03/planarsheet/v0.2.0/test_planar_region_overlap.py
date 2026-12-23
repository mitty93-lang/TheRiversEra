import unittest,itertools
from fractions import Fraction as F
from planar_region_overlap import solve
from test_planar_holes import rect
from test_planar_concave_overlap import reference
def region(x,y,w,h,hx,hy):
    d={"unit":"cm","outer":rect(x,y,w,h),"holes":[rect(x+hx,y+hy,1,1)]}
    cells={(i,j) for i in range(x,x+w) for j in range(y,y+h)}-{(x+hx,y+hy)}
    return d,cells
class Test(unittest.TestCase):
 def test_rectangular_frames(self):
    count=0
    for x,y,hx,hy in itertools.product(range(-2,4),range(-2,4),(1,2),(1,2)):
        a,g=region(0,0,4,4,1,1);b,h=region(x,y,4,4,hx,hy);r=solve({"first":a,"second":b})
        for name,c in (("overlap",g&h),("union",g|h)):
            area,mx,my,xx,yy,xy=reference(c);s=r[name]
            self.assertEqual(F(s["area"]),area);self.assertEqual(s["centroid"],None if not area else [str(mx/area),str(my/area)]);self.assertEqual(list(map(F,s["raw_x2_y2_xy"])),[xx,yy,xy])
        self.assertEqual(F(r["intersection_over_union"]),F(len(g&h),len(g|h)));count+=1
    print("Independent frame-cell cases:",count)
 def test_in_hole(self):
    a={"unit":"cm","outer":rect(0,0,10,10),"holes":[rect(2,2,4,4)]}
    b={"unit":"cm","outer":rect(3,3,1,1),"holes":[]}
    r=solve({"first":a,"second":b});self.assertEqual(r["overlap"]["area"],"0");self.assertEqual(r["union"]["area"],"85")
 def test_invalid_holes(self):
    a={"unit":"cm","outer":rect(0,0,10,10),"holes":[rect(0,1,2,2)]};b={"unit":"cm","outer":rect(3,3,1,1),"holes":[]}
    with self.assertRaises(ValueError):solve({"first":a,"second":b})
