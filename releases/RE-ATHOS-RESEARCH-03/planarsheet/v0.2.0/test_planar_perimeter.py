import unittest,itertools,decimal
from fractions import Fraction as F
from planar_perimeter import solve
from test_planar_holes import rect
class Test(unittest.TestCase):
 def test_frames(self):
  count=0
  for x,y,w,h in itertools.product(range(-2,3),range(-2,3),range(1,4),range(1,4)):
   z=solve({"region":{"unit":"cm","outer":rect(x,y,10,9),"holes":[rect(x+1,y+1,w,h)]},"decimal_digits":30})
   total=38+2*(w+h);self.assertEqual(list(map(F,z["outer_length_interval"])),[38,38]);self.assertEqual(list(map(F,z["total_length_interval"])),[total,total]);self.assertEqual(list(map(F,z["area_over_total_length_squared_interval"])),[F(90-w*h,total*total)]*2);count+=1
  print("Independent rectangular frame cases:",count)
 def test_irrational(self):
  with decimal.localcontext() as ctx:
   ctx.prec=90
   for w,h in itertools.product(range(1,8),repeat=2):
    z=solve({"region":{"unit":"cm","outer":[["0","0"],[str(w),"0"],["0",str(h)]],"holes":[]},"decimal_digits":60})
    def dec(s):a=F(s);return decimal.Decimal(a.numerator)/decimal.Decimal(a.denominator)
    a,b=map(dec,z["total_length_interval"]);v=decimal.Decimal(w+h)+decimal.Decimal(w*w+h*h).sqrt();self.assertTrue(a<=v<=b);self.assertLessEqual(b-a,decimal.Decimal("1e-60"))
 def test_invalid(self):
  with self.assertRaises(ValueError):solve({"region":{"unit":"cm","outer":rect(0,0,4,4),"holes":[rect(0,1,2,2)]},"decimal_digits":30})
