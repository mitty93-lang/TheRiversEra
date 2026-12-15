from itertools import product
from fractions import Fraction as F
from pathlib import Path
import json,unittest
from chargefront import solve,threshold
class Tests(unittest.TestCase):
 def test_exhaustive(self):
    for a in product(range(-2,3),repeat=3):
      for cap,d in product(range(5),range(1,3)):
       expected=None
       if all(-v<=d for v in a):
        for q in range(3):
         found=False
         for start in range(cap+1):
          states={start}
          for v in a:
           states={k for s in states for k in (range(s,min(s+min(v,q),cap)+1) if v>=0 else [s+v]) if k>=0}
          found|=start in states
         if found:expected=q;break
       r=threshold([(F(1),F(v)) for v in a],F(cap),F(d),F(1),F(1),F(1))
       self.assertEqual(r.get('charge_threshold_w'),expected)
 def test_planning_fixture(self):
    d=json.loads(Path(__file__).with_name('EXAMPLE.json').read_text());a,b,c,e=solve(d)['frontier']
    self.assertFalse(a['feasible']);self.assertEqual(a['reason'],'usable capacity')
    self.assertEqual(b['charge_threshold_w'],'798')
    self.assertEqual(e['charge_threshold_w'],'798')
    self.assertEqual(c['witness']['required_j'],'4000000/3')
    self.assertEqual(c['one_step_below']['reason'],'cycle energy deficit')
 def test_true_tradeoff(self):
    trace=[(F(1),F(v)) for v in [10,-5,10,-5,10,10]]
    self.assertEqual(threshold(trace,F(5),F(5),F(1),F(1),F(1,2))['charge_threshold_w'],5)
    self.assertEqual(threshold(trace,F(8),F(5),F(1),F(1),F(1,2))['charge_threshold_w'],F(5,2))
 def test_invalid(self):
    with self.assertRaises(ValueError):solve(json.loads(Path(__file__).with_name('INVALID.json').read_text()))
