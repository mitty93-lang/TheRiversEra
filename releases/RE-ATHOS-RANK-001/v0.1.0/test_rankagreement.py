import unittest,itertools
from fractions import Fraction as F
from rankagreement import audit
class Review(unittest.TestCase):
    def test_tie(self):self.assertEqual(audit([[1,0],[2,2],[2,1],[3,3]])['rho_squared_exact'],'9/10')
    def test_untied_oracle(self):
        for p in itertools.permutations(range(6)):
            z=1-F(6*sum((i-j)**2 for i,j in enumerate(p)),6*35)
            a=audit([list(r) for r in enumerate(p)])
            self.assertEqual(F(a['rho_squared_exact']),z*z)
            self.assertAlmostEqual(float(a['rho']),float(z),places=7)
    def test_constant(self):
        with self.assertRaises(ValueError):audit([[1,1],[1,2]])
