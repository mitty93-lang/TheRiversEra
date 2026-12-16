from fractions import Fraction as F
from itertools import product
import json,subprocess,sys,unittest
from tail_contributors import solve

def oracle(a,b,t):
    def g(x):return min(b,max(0,b+x-t))/F(b)
    q=sorted({F(0),F(a),min(a,max(0,t)),min(a,max(0,t-b))})
    def integ(f):return sum((r-l)*(f(l)+4*f((l+r)/2)+f(r))/6 for l,r in zip(q,q[1:]))/a
    return integ(g),integ(lambda x:x*g(x))
class Test(unittest.TestCase):
    def test_independent_quadrature(self):
        n=0
        for a,b,z in product(range(1,6),range(1,6),(-2,0,3)):
            for i in range(-2,2*(a+b)+3):
                p,x=oracle(a,b,F(i,2));p2,y=oracle(b,a,F(i,2))
                d=solve([(z,z+a),(0,b)],F(i,2)+z)
                self.assertEqual(F(d["probability_above"]),p);self.assertEqual(p,p2)
                self.assertEqual(d["conditional_component_means"],[str(z+x/p),str(y/p)] if p else None)
                n+=1
        self.assertEqual(n,1275)
    def test_cli(self):
        d=json.loads(subprocess.check_output([sys.executable,"-I","-B","tail_contributors.py","EXAMPLE.json"]))
        self.assertEqual((d["probability_above"],d["conditional_component_means"],d["conditional_sum"]),("1/6",["3/4"]*3,"9/4"))
if __name__=="__main__":unittest.main()
