from fractions import Fraction as F
import itertools,unittest
from planar_moments import moments

def record(p):return {"unit":"cm","vertices":[[str(x),str(y)] for x,y in p]}
def rectangle(x,y,w,h):
    a=F(w*h);cx=F(x)+F(w,2);cy=F(y)+F(h,2)
    return a,a*cx,a*cy,a*(cx*cx+F(w*w,12)),a*(cy*cy+F(h*h,12)),a*cx*cy
class Test(unittest.TestCase):
    def test_independent_l_rectangles(self):
        n=0
        for x,y,w,h,b,d in itertools.product(range(-2,3),range(-1,2),range(2,5),range(2,5),range(1,2),range(1,2)):
            pts=[(x,y),(x+w,y),(x+w,y+d),(x+b,y+d),(x+b,y+h),(x,y+h)]
            a,mx,my,xx,yy,xy=map(sum,zip(rectangle(x,y,w,d),rectangle(x,y+d,b,h-d)))
            expect=[xx-mx*mx/a,yy-my*my/a,xy-mx*my/a]
            for v in (pts,pts[::-1]):
                q=moments(record(v));self.assertEqual(list(map(F,q["central_x2_y2_xy"])),expect);self.assertEqual(list(map(F,q["raw_x2_y2_xy"])),[xx,yy,xy]);n+=1
        print("Independent rectangle-union cases:",n)
    def test_triangle(self):
        q=moments(record([(0,0),(2,0),(0,3)]))
        self.assertEqual(list(map(F,q["central_x2_y2_xy"])),[F(2,3),F(3,2),F(-1,2)])
    def test_reject_bowtie(self):
        with self.assertRaises(ValueError):moments(record([(0,0),(2,2),(0,2),(2,0)]))
