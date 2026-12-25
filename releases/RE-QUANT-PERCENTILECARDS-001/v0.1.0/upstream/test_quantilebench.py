import json
import statistics
import subprocess
import sys
import unittest
from fractions import Fraction as F
from quantilebench import compare,number

class Tests(unittest.TestCase):
    def test_illustrative(self):
        self.assertEqual(compare([0,10,20,30],F(1,4)),{"type_1":0,"type_7":F(15,2),"type_8":F(25,6)})
    def test_type7_against_standard_library(self):
        for n in range(2,21):
            a=[F(i*i-3*i) for i in range(n)]
            z=statistics.quantiles(a,n=20,method="inclusive")
            for j,v in enumerate(z,1):
                self.assertEqual(compare(a,F(j,20))["type_7"],v)
    def test_type8_plotting_positions(self):
        for n in range(2,16):
            a=list(range(n))
            for j in range(1,n+1):
                p=(j-F(1,3))/(n+F(1,3))
                self.assertEqual(compare(a,p)["type_8"],j-1)
    def test_endpoints_single_repeated(self):
        for p in (F(0),F(1),F(1,2)):
            self.assertEqual(set(compare([4],p).values()),{4})
        self.assertEqual(set(compare([4,7,7],F(1)).values()),{7})
    def test_reject_bad(self):
        for x in ("NaN","1e99","1/3"):
            with self.assertRaises(ValueError): number(x)
        with self.assertRaises(ValueError): compare([],F(0))
    def test_cli(self):
        v=json.loads(subprocess.check_output([sys.executable,"-B","quantilebench.py","--p","0.25","0","10","20","30"]))
        self.assertEqual(v["type_8"],"25/6")
