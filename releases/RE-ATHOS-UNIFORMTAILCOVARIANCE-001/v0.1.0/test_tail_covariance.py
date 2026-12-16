from fractions import Fraction as F
from itertools import product
import json,subprocess,sys,unittest
from tail_covariance import solve
def direct(a,b,t):
    def low(x):return max(F(0),min(F(b),t-x))
    def span(x):return b-low(x)
    def y(x):return (b*b-low(x)**2)/2
    k=sorted({F(0),F(a),min(a,max(0,t)),min(a,max(0,t-b))})
    def integ(f):return sum((r-l)*(f(l)+4*f((l+r)/2)+f(r))/6 for l,r in zip(k,k[1:]))
    z=integ(span)
    return integ(lambda x:x*y(x))/z-integ(lambda x:x*span(x))*integ(y)/(z*z) if z else None
class Cases(unittest.TestCase):
    def test_independent_slicing(self):
        n=0
        for a,b,z in product(range(1,6),range(1,6),(-2,0,3)):
            for k in range(-2,2*(a+b)+3):
                t=F(k,2);e=direct(a,b,t);s=[(z,z+a),(0,b)]
                got=solve(s,t+z,0,1)
                self.assertEqual(got,solve(s,t+z,1,0))
                self.assertEqual(got["conditional_covariance"],None if e is None else str(e));n+=1
        self.assertEqual(n,1275)
    def test_cli(self):
        raw=subprocess.check_output([sys.executable,"-I","-B","tail_covariance.py","EXAMPLE.json"])
        self.assertEqual(json.loads(raw),{"probability_above":"1/6","conditional_covariance":"-1/80"})
if __name__=="__main__":unittest.main()
