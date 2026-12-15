from fractions import Fraction as F
import itertools
import unittest
from bernsteinbounds import certificate

class BoundsTest(unittest.TestCase):
    def test_centered_control(self):
        a=certificate({'coefficients':['5/16',-1,1],'tolerance':'1/1000'},1)
        self.assertEqual(a['min_enclosure'],['1/16','1/16'])
        self.assertEqual(a['max_enclosure'],['5/16','5/16'])
        self.assertTrue(a['tolerance_met'])
        self.assertEqual(a['leaf_count'],2)
    def test_valid_but_unresolved(self):
        a=certificate({'coefficients':['1/9','-2/3',1],'tolerance':'1/1000'},0)
        self.assertFalse(a['tolerance_met'])
        self.assertLessEqual(F(a['min_enclosure'][0]),0)
        self.assertGreaterEqual(F(a['min_enclosure'][1]),0)
    def test_exhaustive_quadratic_extrema(self):
        checked=0
        for a,b,c in itertools.product(range(-3,4),repeat=3):
            p=lambda x:a*x*x+b*x+c
            candidates=[F(0),F(1)]
            if a and 0<F(-b,2*a)<1:
                candidates.append(F(-b,2*a))
            r=certificate({'coefficients':[c,b,a],'tolerance':'1/128'},8)
            self.assertTrue(r['tolerance_met'])
            for name,value in [('min_enclosure',min(map(p,candidates))),
                               ('max_enclosure',max(map(p,candidates)))]:
                lo,hi=map(F,r[name])
                self.assertTrue(lo<=value<=hi and hi-lo<=F(1,128))
                checked+=1
        self.assertEqual(checked,686)
    def test_higher_degree_sample_check(self):
        cs=[1,-3,2,5,-4,0,1]
        r=certificate({'coefficients':cs,'tolerance':'1/1000'},12)
        lo=F(r['min_enclosure'][0])
        hi=F(r['max_enclosure'][1])
        self.assertTrue(all(lo<=sum(c*F(x,257)**i for i,c in enumerate(cs))<=hi for x in range(258)))
    def test_constant(self):
        r=certificate({'coefficients':['-2/7'],'tolerance':'1/5000'},0)
        self.assertEqual(r['min_enclosure'],r['max_enclosure'])
        self.assertEqual(r['min_enclosure'],['-2/7','-2/7'])
    def test_reject_zero_tolerance_floats_and_large_degree(self):
        for spec in ({'coefficients':[1],'tolerance':0},
                     {'coefficients':[1.5],'tolerance':1},
                     {'coefficients':[1]*14,'tolerance':1}):
            with self.assertRaises(ValueError):certificate(spec,4)
