from fractions import Fraction as F
from math import comb,factorial
from pathlib import Path
import json,unittest
from orthogonalwitness import audit
class BasisTest(unittest.TestCase):
    def test_known_shifted(self):
        self.assertEqual(audit(json.loads(Path('EXAMPLE.json').read_text())),json.loads(Path('EXAMPLE-RESULT.json').read_text()))
    def test_independent_rodrigues(self):
        got=audit({'interval':[-1,1],'max_degree':12})['basis']
        for n,row in enumerate(got):
            terms=[F(0)]*(n+1)
            lc=F(comb(2*n,n),2**n)
            for k in range(n+1):
                if 2*k>=n:
                    terms[2*k-n]=F(comb(n,k)*(-1)**(n-k)*factorial(2*k),factorial(2*k-n)*2**n*factorial(n))/lc
            self.assertEqual(list(map(F,row['coefficients'])),terms)
            self.assertEqual(F(row['integral_square']),F(2,2*n+1)/lc**2)
    def test_translated_and_invalid(self):
        a=audit({'interval':['-1/3','5/3'],'max_degree':1})['basis'][1]
        self.assertEqual(a['coefficients'],['-2/3','1'])
        self.assertEqual(a['integral_square'],'2/3')
        with self.assertRaises(ValueError):audit(json.loads(Path('INVALID.json').read_text()))
