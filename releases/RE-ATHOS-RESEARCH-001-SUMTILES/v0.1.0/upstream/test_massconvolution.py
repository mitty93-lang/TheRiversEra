from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from math import comb
import json,random,unittest
from pathlib import Path
from massconvolution import compute
class MassTest(unittest.TestCase):
    def test_golden(self):
        self.assertEqual(compute(json.loads(Path('EXAMPLE.json').read_text())),json.loads(Path('EXAMPLE-RESULT.json').read_text()))
    def test_analytic_binomial(self):
        for n in range(1,14):
            r=compute({'independent_terms':[[[0,'2/3'],[1,'1/3']]]*n,'threshold':n})
            self.assertEqual(r['pmf'],[[k,str(F(comb(n,k)*2**(n-k),3**n))] for k in range(n+1)])
            self.assertEqual(F(r['variance']),F(2*n,9))
    def test_independent_enumeration(self):
        rand=random.Random(53)
        for _ in range(96):
            s=[rand.sample(range(-10,10),4) for k in range(3)]
            count=defaultdict(int)
            for values in product(*s):count[sum(values)]+=1
            v=compute({'independent_terms':[[[x,'1/4'] for x in a] for a in s],'threshold':0})
            self.assertEqual(v['pmf'],[[x,str(F(q,64))] for x,q in sorted(count.items())])
    def test_invalid_mass(self):
        with self.assertRaisesRegex(ValueError,'sum exactly'):
            compute(json.loads(Path('INVALID.json').read_text()))
