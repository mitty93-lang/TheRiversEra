import unittest,itertools
from fractions import Fraction as F
from planar_partition import solve
from test_planar_moments import record,rectangle
class PartitionTest(unittest.TestCase):
 def test_orthogonal_notches(self):
    count=0
    for x,y,w,h,b,d in itertools.product(range(-2,3),range(-1,2),range(3,6),range(2,5),range(1,2),range(1,2)):
        p=[(x,y),(x+w,y),(x+w,y+h),(x+w-b,y+h),(x+w-b,y+d),(x+b,y+d),(x+b,y+h),(x,y+h)]
        base=rectangle(x,y,w,h);hole=rectangle(x+b,y+d,w-2*b,h-d)
        a,mx,my,xx,yy,xy=[u-v for u,v in zip(base,hole)]
        for q in (p,p[::-1]):
            r=solve(record(q));self.assertEqual(F(r["area"]),a);self.assertEqual(list(map(F,r["centroid"])),[mx/a,my/a]);self.assertEqual(list(map(F,r["raw_x2_y2_xy"])),[xx,yy,xy]);count+=1
    print("Independent orthogonal partition cases:",count)
 def test_collinear(self):
    p=record([(0,0),(1,0),(2,0),(2,2),(0,2)])
    r=solve(p);self.assertEqual(r["area"],"4");self.assertEqual(len(r["triangles"]),2)
 def test_bowtie(self):
    with self.assertRaises(ValueError):solve(record([(0,0),(2,2),(0,2),(2,0)]))
