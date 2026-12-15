import math, unittest
from acousticledger import audit
class LedgerTest(unittest.TestCase):
    def test_analytic(self):
        a=audit({'end_seconds':30,'intervals':[[0,10,60,'A'],[10,20,70,'A']]})
        self.assertEqual(a['observed_leq_db'],'67.403627')
        self.assertIsNone(a['full_period_leq_db'])
        self.assertEqual(a['unobserved_ranges'],[[20,30]])
    def test_reference_grid(self):
        for l in range(40,81,5):
            for t in range(1,10):
                a=audit({'end_seconds':10,'intervals':[[t,10,l,'Z'],[0,t,50,'Z']]})
                expected=10*math.log10((t*10**5+(10-t)*10**(l/10))/10)
                self.assertAlmostEqual(float(a['full_period_leq_db']),expected,places=6)
    def test_invalid(self):
        for r in ([[0,3,40,'A'],[2,4,50,'A']],[[0,2,40,'A'],[2,4,50,'C']],[[0,2,'NaN','A']]):
            with self.assertRaises(ValueError):audit({'end_seconds':4,'intervals':r})
