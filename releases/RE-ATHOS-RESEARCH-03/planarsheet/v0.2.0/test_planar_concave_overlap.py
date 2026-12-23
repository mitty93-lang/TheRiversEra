import unittest,itertools,subprocess,sys
from pathlib import Path
from fractions import Fraction as F
from planar_concave_overlap import solve
from test_planar_moments import record,rectangle
def shape(x,y,w,h):
    p=[(x,y),(x+w,y),(x+w,y+1),(x+1,y+1),(x+1,y+h),(x,y+h)]
    cells={(i,j) for i in range(x,x+w) for j in range(y,y+h) if i==x or j==y}
    return p,cells
def reference(cells):
    if not cells:return (F(0),)*6
    return tuple(sum(r[i] for r in (rectangle(x,y,1,1) for x,y in cells)) for i in range(6))
class Test(unittest.TestCase):
 def test_orthogonal_overlap(self):
    n=0
    for w,h,x,y,u,v in itertools.product((2,3),(2,4),(-2,0,1,3),(-2,0,1,3),(2,3),(2,3)):
        p,a=shape(0,0,w,h);q,b=shape(x,y,u,v);r=solve({"first":record(p),"second":record(q[::-1] if n%2 else q)})
        for label,cells in (("overlap",a&b),("union",a|b)):
            area,mx,my,xx,yy,xy=reference(cells)
            k=r[label];self.assertEqual(F(k["area"]),area);self.assertEqual(k["centroid"],None if not area else [str(mx/area),str(my/area)]);self.assertEqual(list(map(F,k["raw_x2_y2_xy"])),[xx,yy,xy])
        self.assertEqual(F(r["intersection_over_union"]),F(len(a&b),len(a|b)));n+=1
    print("Independent grid-cell reference cases:",n)
 def test_triangle_fractional(self):
    p=record([(0,0),(2,0),(0,2)]);q=record([(1,0),(3,0),(1,2)])
    r=solve({"first":p,"second":q});self.assertEqual(r["overlap"]["area"],"1/2");self.assertEqual(r["overlap"]["centroid"],["4/3","1/3"])
 def test_invalid(self):
    p=record([(0,0),(2,2),(0,2),(2,0)])
    q=record([(0,0),(1,0),(0,1)])
    with self.assertRaises(ValueError):solve({"first":p,"second":q})
    q["unit"]="m"
    with self.assertRaises(ValueError):solve({"first":p,"second":q})
