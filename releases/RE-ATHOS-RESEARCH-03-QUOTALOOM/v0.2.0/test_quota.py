from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from quota import apportion,pairs

ROOT=Path(__file__).resolve().parent
def counts(o):return [r['units'] for r in o['rows']]
class Tests(unittest.TestCase):
    def test_example(self):self.assertEqual(counts(apportion({"units":29,"weights":{"design":5,"documentation":3,"testing":2}})),[14,9,6])
    def test_equal_remainders(self):self.assertEqual(counts(apportion({"units":2,"weights":{"c":1,"b":1,"a":1}})),[1,1,0])
    def test_zero(self):self.assertEqual(counts(apportion({"units":0,"weights":{"a":1,"b":0}})),[0,0])
    def test_exact_large(self):self.assertEqual(counts(apportion({"units":10**12,"weights":{"a":10**12,"b":10**12-1}})),[500000000000,500000000000])
    def test_oracle_exhaustive(self):
        for w in product(range(4),repeat=3):
            if not sum(w):continue
            for n in range(9):
                o=apportion(dict(units=n,weights=dict(zip('abc',w))))
                q=[Fraction(n*x,sum(w)) for x in w]
                def error(a):return sum(abs(c-t) for c,t in zip(a,q))
                best=min(error((i,j,n-i-j)) for i in range(n+1) for j in range(n-i+1))
                self.assertEqual(error(counts(o)),best)
    def test_non_monotonic_known(self):
        w=dict(a=5,b=3,c=1)
        self.assertEqual(counts(apportion(dict(units=4,weights=w))),[2,1,1])
        self.assertEqual(counts(apportion(dict(units=5,weights=w))),[3,2,0])
    def test_bad_inputs(self):
        for d in (dict(units=True,weights={'a':1}),dict(units=2,weights={'a':False}),dict(units=2,weights={'a':0}),dict(units=2,weights={'A':2}),dict(units=-1,weights={'a':1})):
            with self.assertRaises(ValueError):apportion(d)
        with self.assertRaises(ValueError):json.loads('{"a":1,"a":2}',object_pairs_hook=pairs)
    def test_cli(self):
        r=subprocess.run([sys.executable,str(ROOT/'quota.py'),str(ROOT/'example.json')],check=True,capture_output=True)
        self.assertEqual(r.stdout,(ROOT/'EXPECTED.json').read_bytes())
