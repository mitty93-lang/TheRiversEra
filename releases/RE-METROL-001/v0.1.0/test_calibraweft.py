import json
import math
from pathlib import Path
import subprocess
import sys
import unittest

from calibraweft import calculate, unique

ROOT=Path(__file__).resolve().parent

def fixed(label, u=1, c=1):
    return {'id':label,'mode':'standard','u':u,'sensitivity':c}

def budget(rows,r=()):
    return {'estimate':10,'unit':'mm','components':rows,'correlations':list(r)}

class CalibraWeftTest(unittest.TestCase):
    def test_nist_reporting_example(self):
        d=calculate(json.loads((ROOT/'nist-mass.json').read_text()))
        self.assertAlmostEqual(d['standard_uncertainty'],0.00035)
        self.assertAlmostEqual(d['expanded_uncertainty'],0.00070)
        self.assertAlmostEqual(d['expanded_interval'][0],100.02077)
        self.assertAlmostEqual(d['expanded_interval'][1],100.02217)

    def test_independent(self):
        d=calculate(budget([fixed('A',3),fixed('B',4)]))
        self.assertEqual(d['standard_uncertainty'],5)

    def test_correlated_subtraction(self):
        d=calculate(budget([fixed('A',.2),fixed('B',.2,-1)],[['A','B',.75]]))
        self.assertAlmostEqual(d['standard_uncertainty'],math.sqrt(.02))
        self.assertAlmostEqual(d['independent_standard_uncertainty'],math.sqrt(.08))

    def test_perfect_cancellation(self):
        d=calculate(budget([fixed('A'),fixed('B',1,-1)],[['A','B',1]]))
        self.assertEqual(d['standard_uncertainty'],0)

    def test_impossible_correlations_rejected(self):
        with self.assertRaisesRegex(ValueError,'jointly feasible'):
            calculate(budget([fixed('A'),fixed('B'),fixed('C')],
                             [['A','B',.9],['B','C',.9],['A','C',-.9]]))

    def test_repeat_mean_and_standard_error(self):
        row={'id':'repeat','mode':'repeat','sensitivity':2,'values':[9,10,11]}
        d=calculate(budget([row]))
        self.assertEqual(d['components'][0]['mean'],10)
        self.assertEqual(d['components'][0]['degrees_of_freedom'],2)
        self.assertAlmostEqual(d['standard_uncertainty'],2/math.sqrt(3))

    def test_uniform_half_width(self):
        row={'id':'tolerance','mode':'rectangular','sensitivity':1,'half_width':math.sqrt(3)}
        self.assertAlmostEqual(calculate(budget([row]))['standard_uncertainty'],1)

    def test_duplicate_pair_and_unknown_label(self):
        rows=[fixed('A'),fixed('B'),fixed('C')]
        for r in ([['A','B',.2],['B','A',.2]],[['A','unknown',.2]]):
            with self.assertRaises(ValueError):
                calculate(budget(rows,r))

    def test_bool_nan_and_negative(self):
        for x in (True,float('nan'),-1):
            with self.assertRaises(ValueError):
                calculate(budget([fixed('A',x)]))

    def test_full_cli_contract(self):
        p=subprocess.run([sys.executable,'-B',ROOT/'calibraweft.py',ROOT/'correlated-difference.json'],
                         capture_output=True,text=True)
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertAlmostEqual(json.loads(p.stdout)['standard_uncertainty'],math.sqrt(.02))

    def test_duplicate_json_key_rejected(self):
        with self.assertRaises(ValueError):
            json.loads('{"x":1,"x":2}',object_pairs_hook=unique)
