import unittest,itertools
from fractions import Fraction as F
from planar_holes import solve
from test_planar_moments import rectangle
def rect(x,y,w,h):return [[str(a),str(b)] for a,b in [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]]
class Test(unittest.TestCase):
    def test_exact_rectangle_subtraction(self):
        checks=0
        for x,y,w,h in itertools.product(range(-2,3),range(-2,3),range(1,4),range(1,4)):
            outer=rect(x,y,12,12);holes=[rect(x+1,y+1,w,h),rect(x+6,y+6,2,3)]
            r=[rectangle(x,y,12,12),rectangle(x+1,y+1,w,h),rectangle(x+6,y+6,2,3)]
            a,mx,my,xx,yy,xy=[u-v-z for u,v,z in zip(*r)]
            expected=[xx-mx*mx/a,yy-my*my/a,xy-mx*my/a]
            for pair in (holes,[holes[1][::-1],holes[0][::-1]]):
                d=solve({"unit":"cm","outer":outer,"holes":pair});self.assertEqual(F(d["area_exact"]),a);self.assertEqual(list(map(F,d["central_x2_y2_xy"])),expected);checks+=1
        print("Independent rectangle-hole cases:",checks)
    def test_invalid(self):
        o=rect(0,0,10,10)
        for h in [[rect(0,1,2,2)],[rect(11,1,2,2)],[rect(1,1,4,4),rect(2,2,1,1)],[rect(1,1,4,4),rect(3,3,4,4)]]:
            with self.assertRaises(ValueError):solve({"unit":"cm","outer":o,"holes":h})
    def test_notch_outside(self):
        o=[["0","0"],["5","0"],["5","1"],["1","1"],["1","5"],["0","5"]]
        with self.assertRaises(ValueError):solve({"unit":"cm","outer":o,"holes":[rect(2,2,1,1)]})
