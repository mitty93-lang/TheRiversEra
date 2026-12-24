import hashlib
from fractions import Fraction
import itertools
import json
from math import gcd
from pathlib import Path
import subprocess
import sys
import unittest
from variance import evaluate,psd,unique

ROOT=Path(__file__).resolve().parent
def fixture():
    return json.loads((ROOT/'example.json').read_bytes())
class Tests(unittest.TestCase):
    def test_reference_example(self):
        r=evaluate(fixture())
        self.assertEqual((r['estimate_exact'],r['variance_exact'],r['cross_variance_exact']),('136/5','1/50','-3/50'))
    def test_independent_enumeration(self):
        d=fixture()
        d['covariance']=[['13','9'],['9','25']]
        # Unit independent +/- shocks S, U, V; measurements 3S+2U and 3S+4V.
        outcomes=[(3*s+2*u)-(3*s+4*v) for s,u,v in itertools.product((-1,1),repeat=3)]
        expect=Fraction(sum(x*x for x in outcomes),len(outcomes))
        self.assertEqual(Fraction(evaluate(d)['variance_exact']),expect)
    def test_perfect_positive_correlation(self):
        d=fixture();d['covariance']=[['1','1'],['1','1']]
        r=evaluate(d)
        self.assertEqual((r['covariance_rank'],r['variance_exact'],r['standard_uncertainty']),(1,'0',{'exact_fraction':'0'}))
    def test_perfect_negative_correlation(self):
        d=fixture();d['covariance']=[['1','-1'],['-1','1']]
        self.assertEqual(evaluate(d)['standard_uncertainty'],{'exact_fraction':'2'})
    def test_zero_pivots(self):
        self.assertEqual(psd([[Fraction(0),Fraction(0)],[Fraction(0),Fraction(1)]]),1)
    def test_zero_pivot_nonzero_cross_rejected(self):
        d=fixture();d['covariance']=[['0','1'],['1','1']]
        with self.assertRaisesRegex(ValueError,'semidefinite'):evaluate(d)
    def test_pairwise_plausible_but_indefinite(self):
        a=[[1,Fraction(7,10),Fraction(7,10)],[Fraction(7,10),1,Fraction(-7,10)],[Fraction(7,10),Fraction(-7,10),1]]
        a=[list(map(Fraction,r)) for r in a]
        with self.assertRaisesRegex(ValueError,'semidefinite'):psd(a)
    def test_schema_errors(self):
        for a in ([['1']], [['1','0'],['1','1']], [[1,'0'],['0','1']], [['NaN','0'],['0','1']]):
            d=fixture();d['covariance']=a
            with self.subTest(a=a),self.assertRaises(ValueError):evaluate(d)
        with self.assertRaisesRegex(ValueError,'duplicate'):json.loads('{"a": 1,"a": 2}',object_pairs_hook=unique)
    def test_identity_at_full_size(self):
        n=24
        d=dict(output_unit='mm',offset='0',inputs=[dict(name=f'x{i}',value='1',sensitivity='1') for i in range(n)],covariance=[[str(int(i==j)) for j in range(n)] for i in range(n)])
        self.assertEqual(evaluate(d)['variance_exact'],'24')
    def test_cli_snapshot_and_error(self):
        cmd=[sys.executable,str(ROOT/'variance.py')]
        r=subprocess.run(cmd+[str(ROOT/'example.json')],check=True,capture_output=True)
        self.assertEqual(r.stdout,(ROOT/'EXPECTED.json').read_bytes())
        r=subprocess.run(cmd+[str(ROOT/'NO-FILE')],capture_output=True)
        self.assertEqual(r.returncode,2)
        self.assertEqual(r.stdout,b'')
