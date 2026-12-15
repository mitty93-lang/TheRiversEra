from fractions import Fraction as F
from itertools import product
import unittest
from airmasscorrection import audit
class Weigh(unittest.TestCase):
    def test_reference_model(self):
        a,b=audit([[1000,'1.2',8000,8000],[1000,'1.2',1000,8000]])['weighings']
        self.assertEqual(a,{'model_mass':'1000','add_to_indicated_mass':'0'})
        self.assertAlmostEqual(float(F(b['model_mass'])),1001.0512615,places=6)
    def test_independent_displaced_mass(self):
        cases=0
        for m,a,s,w in product((1,5,50,1000),('0','1.2','1.38'),(700,1000,2700,8000),(2700,8000,8400)):
            v=audit([[m,a,s,w]])['weighings'][0]
            t=F(v['model_mass']);a=F(a)
            self.assertEqual(t-a*(t/s),m-a*F(m,w))
            self.assertEqual(t-m,F(v['add_to_indicated_mass']))
            cases+=1
        self.assertEqual(cases,144)
    def test_bad(self):
        with self.assertRaises(ValueError):audit([[1000,'1.2','1.2',8000]])
