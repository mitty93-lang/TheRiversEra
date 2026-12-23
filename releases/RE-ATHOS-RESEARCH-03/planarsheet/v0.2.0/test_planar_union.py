import unittest,itertools
from fractions import Fraction as F
from planar_union import solve
from test_planar_moments import rectangle,record
from test_planar_holes import rect
class UnionTest(unittest.TestCase):
 def test_reference_rectangles(self):
    count=0
    for x,y,w,h,i,j in itertools.product(range(-2,3),range(-1,2),range(1,4),range(1,4),range(-2,4),range(-1,4)):
        a=max(x,i);b=min(x+w,i+3);c=max(y,j);d=min(y+h,j+2)
        r1=rectangle(x,y,w,h);r2=rectangle(i,j,3,2);r3=rectangle(a,c,b-a,d-c) if a<b and c<d else (0,)*6
        area,mx,my,xx,yy,xy=[u+v-z for u,v,z in zip(r1,r2,r3)]
        out=solve({"first":{"unit":"cm","vertices":rect(x,y,w,h)},"second":{"unit":"cm","vertices":rect(i,j,3,2)[::-1]}})
        self.assertEqual(F(out["union_area"]),area)
        self.assertEqual(list(map(F,out["union_centroid"])),[mx/area,my/area])
        self.assertEqual(list(map(F,out["raw_x2_y2_xy"])),[xx,yy,xy])
        self.assertEqual(list(map(F,out["central_x2_y2_xy"])),[xx-mx*mx/area,yy-my*my/area,xy-mx*my/area]);count+=1
    print("Independent rectangle union moment cases:",count)
 def test_identical_triangle(self):
    p=record([(0,0),(2,0),(0,3)])
    r=solve({"first":p,"second":p})
    self.assertEqual(r["union_area"],"3");self.assertEqual(r["central_x2_y2_xy"],["2/3","3/2","-1/2"])
 def test_symmetry(self):
    a=record([(0,0),(4,0),(0,4)]);b=record([(1,1),(4,1),(4,4),(1,4)])
    x=solve({"first":a,"second":b});self.assertEqual(x,solve({"first":b,"second":a}));self.assertEqual(x["union_area"],"15")
