from fractions import Fraction as F
from itertools import product
import json,subprocess,sys,unittest
from tail_spread import solve

def oracle(a,b,t,k):
    def inner(x):
        u=max(F(0),min(F(b),t-x))
        return ((b+x-t)**(k+1)-(u+x-t)**(k+1))/(k+1) if u<b else F(0)
    pts=sorted({F(0),F(a),min(a,max(0,t)),min(a,max(0,t-b))})
    return sum((r-l)*(inner(l)+4*inner((l+r)/2)+inner(r))/6 for l,r in zip(pts,pts[1:]))/(a*b)
class Test(unittest.TestCase):
    def test_sliced_cubic_quadrature(self):
        n=0
        for a,b,z in product(range(1,6),range(1,6),(-2,0,3)):
            for i in range(-2,2*(a+b)+3):
                t=F(i,2)
                p,m,v=[oracle(a,b,t,k) for k in range(3)]
                expected=dict(probability_above=str(p),expected_squared_excess=str(v),conditional_variance=str(v/p-(m/p)**2) if p else None)
                self.assertEqual(solve([(z,z+a),(0,b)],t+z),expected);n+=1
        self.assertEqual(n,1275)
    def test_cli(self):
        v=json.loads(subprocess.check_output([sys.executable,"-I","-B","tail_spread.py","EXAMPLE.json"]))
        self.assertEqual(v,{"probability_above":"1/6","expected_squared_excess":"1/60","conditional_variance":"3/80"})
if __name__=="__main__":unittest.main()
