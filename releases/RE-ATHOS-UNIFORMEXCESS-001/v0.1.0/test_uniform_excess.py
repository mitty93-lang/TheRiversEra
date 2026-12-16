import json,subprocess,sys,unittest
from fractions import Fraction as F
from itertools import product
from uniform_excess import solve

class T(unittest.TestCase):
    def test_independent_piecewise_quadrature(self):
        count=0
        for a,b,offset in product(range(1,7),range(1,7),(-2,0,3)):
            for k in range(-2,2*(a+b)+3):
                x=F(k,2)
                def inner(u):
                    v=x-u
                    return F(b,2)-v if v<=0 else (b-v)**2/(2*b) if v<b else F(0)
                knots=sorted({F(0),F(a),max(0,min(a,x)),max(0,min(a,x-b))})
                y=sum((r-l)*(inner(l)+4*inner((l+r)/2)+inner(r))/6
                      for l,r in zip(knots,knots[1:]))/a
                z=solve([(offset,offset+a),(0,b)],x+offset)
                self.assertEqual(F(z["expected_excess"]),y)
                count+=1
        self.assertEqual(count,2052)
    def test_isolated_cli(self):
        r=json.loads(subprocess.check_output([sys.executable,"-I","-B","uniform_excess.py","EXAMPLE.json"]))
        self.assertEqual(r,{"probability_above":"1/6","expected_excess":"1/24","mean_excess_when_above":"1/4"})
if __name__=="__main__":unittest.main()
