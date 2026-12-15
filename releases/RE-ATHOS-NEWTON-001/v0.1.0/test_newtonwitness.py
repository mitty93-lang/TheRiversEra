from fractions import Fraction as F
from math import prod
from random import Random
import unittest
from newtonwitness import report

def lagrange(points, x):
    return sum(y*prod(F(x-q,p-q) for q,_ in points if q != p) for p,y in points)

class NewtonTests(unittest.TestCase):
    def test_cubic(self):
        r=report({'samples':[[0,0],[1,1],[2,8],[3,27]],'queries':['1/2',3,4]})
        self.assertEqual(r['coefficients'],['0','1','3','1'])
        self.assertEqual([p['value'] for p in r['queries']],['1/8','27','64'])
        self.assertEqual([p['relation'] for p in r['queries']],['inside','sample','outside'])
    def test_independent_lagrange(self):
        rng=Random(1410)
        for n in range(2,10):
            for count in range(12):
                xs=rng.sample(range(-15,16),n)
                pts=[(x,rng.randrange(-20,21)) for x in xs]
                queries=[F(-3,2),F(0),F(4,3),F(18)]
                result=report(dict(samples=[list(v) for v in pts],queries=list(map(str,queries))))
                for x,q in zip(queries,result['queries']):
                    self.assertEqual(F(q['value']),lagrange(pts,x))
                for i,(x,y) in enumerate(pts):
                    expected=lagrange(pts[:i]+pts[i+1:],x)
                    got=result['leave_one_out'][i]
                    self.assertEqual((F(got['predicted']),F(got['observed_minus_predicted'])),(expected,y-expected))
    def test_invalid_and_rational(self):
        with self.assertRaises(ValueError):
            report({'samples':[[1,0],['2/2',1]],'queries':[0]})
        r=report({'samples':[['1/2',0],['1/3','-1/6']],'queries':['5/12']})
        self.assertEqual(r['queries'][0]['value'],'-1/12')
