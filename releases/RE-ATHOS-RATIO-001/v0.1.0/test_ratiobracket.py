from fractions import Fraction as F
import unittest
from ratiobracket import solve
class RatioTests(unittest.TestCase):
    def test_python_documented_control(self):
        r=solve({'targets':['3.141592653589793'],'max_denominator':1000})['results'][0]
        self.assertEqual(r['nearest'],'355/113')
    def test_independent_standard_library_and_enumeration(self):
        cases=0
        for n in range(1,14):
            for p in range(-20,21):
                x=F(p,17)
                a=solve({'targets':[str(x)],'max_denominator':n})['results'][0]
                ref=x.limit_denominator(n)
                self.assertEqual(abs(F(a['nearest'])-x),abs(ref-x))
                candidates={F(k,q) for q in range(1,n+1) for k in range(-2*q,2*q+1)}
                self.assertEqual(F(a['lower']),max(v for v in candidates if v<=x))
                self.assertEqual(F(a['upper']),min(v for v in candidates if v>=x))
                cases+=1
        self.assertEqual(cases,533)
    def test_tie_and_rejection(self):
        self.assertEqual(solve({'targets':['1/2'],'max_denominator':1})['results'][0]['nearest'],'0')
        with self.assertRaises(ValueError):solve({'targets':['0'],'max_denominator':0})
