import unittest,itertools
from fractions import Fraction as F
from planar_coverage import solve
from test_planar_region_overlap import region
from test_planar_concave_overlap import reference
class Test(unittest.TestCase):
 def test_frame_multiplicity(self):
  cases=0
  for x,y,u,v in itertools.product((-2,0,2),repeat=4):
   a,g=region(0,0,4,4,1,1);b,h=region(x,y,4,4,2,2);c,k=region(u,v,4,4,1,2)
   z=solve({"regions":[a,b,c]});allcells=g|h|k
   for n,name in enumerate(("exactly_one","exactly_two","exactly_three"),1):
    cells={i for i in allcells if sum(i in t for t in (g,h,k))==n};area,mx,my,xx,yy,xy=reference(cells);s=z[name]
    self.assertEqual(F(s["area"]),area);self.assertEqual(s["centroid"],None if not area else [str(mx/area),str(my/area)]);self.assertEqual(list(map(F,s["raw_x2_y2_xy"])),[xx,yy,xy])
   self.assertEqual(F(z["union"]["area"]),len(allcells));cases+=1
  print("Independent triple-frame cell cases:",cases)
 def test_identical(self):
  a,_=region(0,0,4,4,1,1);z=solve({"regions":[a,a,a]});self.assertEqual(z["exactly_one"]["area"],"0");self.assertEqual(z["exactly_two"]["area"],"0");self.assertEqual(z["exactly_three"]["area"],"15")
 def test_invalid_units(self):
  a,_=region(0,0,4,4,1,1);b={**a,"unit":"m"}
  with self.assertRaises(ValueError):solve({"regions":[a,b,a]})
