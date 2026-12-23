import unittest,itertools,decimal
from fractions import Fraction as F
from planar_spread import solve,sqrt_bounds
from test_planar_holes import rect
class Test(unittest.TestCase):
 def test_rectangle_rational_rotations(self):
    n=0
    for w,h,t,x,y in itertools.product(range(1,6),range(1,5),[(1,0),(F(3,5),F(4,5)),(F(5,13),F(12,13))],(-1,2),(-2,3)):
      a,b=t;p=[(0,0),(w,0),(w,h),(0,h)]
      verts=[[str(a*u-b*v+x),str(b*u+a*v+y)] for u,v in p]
      # base validator accepts decimal strings, so rational rotations are represented exactly when finite.
      if any("/" in q for v in verts for q in v):
       if t==(F(5,13),F(12,13)):continue
       verts=[[str(decimal.Decimal((a*u-b*v+x).numerator)/decimal.Decimal((a*u-b*v+x).denominator)),str(decimal.Decimal((b*u+a*v+y).numerator)/decimal.Decimal((b*u+a*v+y).denominator))] for u,v in p]
      r=solve({"region":{"unit":"cm","outer":verts,"holes":[]},"decimal_digits":20})
      expected=sorted((F(w*w,12),F(h*h,12)))
      for interval,v in zip(r["principal_variance_intervals"],expected):
       l,h2=map(F,interval);self.assertTrue(l<=v<=h2);self.assertLessEqual(h2-l,F(1,10**20))
      n+=1
    print("Independent rectangle spread cases:",n)
 def test_exact_bracket(self):
    for n,d in itertools.product(range(1,32),range(1,12)):
      x=F(n,d);lo,hi=sqrt_bounds(x,30);self.assertTrue(lo*lo<=x<=hi*hi)
      self.assertLessEqual(hi-lo,F(1,10**30))
    self.assertEqual(sqrt_bounds(F(9,25),10),(F(3,5),F(3,5)))
 def test_hole_square_symmetry(self):
    r=solve({"region":{"unit":"cm","outer":rect(0,0,6,6),"holes":[rect(2,2,2,2)]},"decimal_digits":30})
    self.assertTrue(r["isotropic"]);self.assertEqual(r["principal_variance_intervals"],[["10/3","10/3"],["10/3","10/3"]])

 def test_asymmetric_hole(self):
    r=solve({"region":{"unit":"cm","outer":rect(0,0,7,6),"holes":[rect(1,1,2,1)]},"decimal_digits":50})
    self.assertFalse(r["isotropic"])
    with decimal.localcontext() as ctx:
      ctx.prec=90
      def dec(x):
       q=F(x);return decimal.Decimal(q.numerator)/decimal.Decimal(q.denominator)
      a,b=map(dec,(r["trace"],r["discriminant"]))
      for q,v in zip(r["principal_variance_intervals"],((a-b.sqrt())/2,(a+b.sqrt())/2)):
       lo,hi=map(dec,q);self.assertTrue(lo<=v<=hi)
