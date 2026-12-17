import json, unittest
from fractions import Fraction as F
from itertools import combinations,product
from pathlib import Path
from quantized_probe import solve

def oracle(ts,t,q,p,e):
    # Direct fixed-common-code constraints, independent of the production cut sweep.
    def tails(x,z):
        w=[(3+x)/12,(1-x)/4,(1+x)/4,(3-x)/12]
        return sum(wi*min(F(1),max(F(0),i+1-z)) for i,wi in enumerate(w))
    def excess(x):
        return sum(w*(max(F(0),i+1-t)**2-max(F(0),i-t)**2)/2
                   for i,w in enumerate([(3+x)/12,(1-x)/4,(1+x)/4,(3-x)/12]))
    best=F(0)
    for J in combinations(ts,len(ts)-2*e):
        ab=[(tails(F(0),z),tails(F(1),z)-tails(F(0),z)) for z in J]
        ranges=[range((a-abs(b)-p)//q,(a+abs(b)-p)//q+1) for a,b in ab]
        for B in product(*ranges):
            lo,hi=-F(1),F(1)
            for (a,b),k in zip(ab,B):
                if b:
                    u,v=(p+q*k-a)/b,(p+q*(k+1)-a)/b
                    lo,hi=max(lo,min(u,v)),min(hi,max(u,v))
            if lo>hi:continue
            if any((a+b*(lo+hi)/2-p)//q!=k for (a,b),k in zip(ab,B)):continue
            best=max(best,abs(excess(hi)-excess(lo)))
    return best

class Quantized(unittest.TestCase):
    def test_sweep(self):
        for ps,d,q,e in product([['1/2','1','3/2','5/2','3'],['1','1','2','3','3'],['1/2','4/3','2','9/4','11/3'],['0','1','2','3','4']],['1/2','3/2','3'],['1/12','1/9','1/5'],[0,1]):
            p=[F(q)*i/4 for i in range(4)]
            out=solve(ps,d,q,p,e)
            self.assertEqual([F(x['excess_width']) for x in out['candidates']],
                             [oracle(tuple(map(F,ps)),F(d),F(q),o,e) for o in p])
    def test_worked(self):
        d=json.loads(Path(__file__).with_name('EXAMPLE.json').read_text())
        r=solve(**d);self.assertEqual(r['best_excess_width'],'5/96')
        self.assertEqual(r['candidates'][0]['excess_width'],'5/48')
        self.assertEqual(r,json.loads(Path(__file__).with_name('EXAMPLE-RESULT.json').read_text()))
    def test_invalid(self):
        for kwargs in [dict(step=0),dict(phases=[1]),dict(errors=2),dict(errors=True)]:
            d=dict(probes=[0,1],target=1,step='1/12',phases=[0],errors=1)
            with self.assertRaises(ValueError):solve(**(d|kwargs))

if __name__=='__main__':unittest.main()
