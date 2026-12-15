from pathlib import Path
from fractions import Fraction as F
from math import comb
import json,unittest
from switchholdout import solve
def fixture():
    return json.loads(Path(__file__).with_name('EXAMPLE.json').read_text())
def tail(k,n,p):return sum(comb(n,j)*p**j*(1-p)**(n-j) for j in range(k,n+1))
class Tests(unittest.TestCase):
 def test_base_contrast_and_replay(self):
    y=solve(fixture());self.assertTrue(y['qualified'])
    self.assertEqual(y['calibrated_threshold'],65)
    self.assertTrue(all(not v['fixed']['qualified'] for v in y['evaluations']))
    self.assertEqual((y['replay']['final_revision'],y['replay']['metrics']['undos']),(3,1))
 def test_independent_tail_boundary(self):
    x=fixture()
    for n in (7,18,30,60):
     for k in range(1,n+1,max(1,n//8)):
      x['evaluations'][0]['intended']=[80]*k+[40]*(n-k)
      r=solve(x);b=F(r['evaluations'][0]['calibrated']['intended_accept_lower']);a=F(r['tail_budget'])
      self.assertLessEqual(tail(k,n,b),a)
      self.assertGreater(tail(k,n,b+F(1,1000)),a)
 def test_failed_holdout_refuses_replay_and_invalid(self):
    x=fixture();x['evaluations'][0]['noise']=[80]*60
    r=solve(x);self.assertFalse(r['qualified']);self.assertIsNone(r['replay'])
    with self.assertRaises(ValueError):solve(json.loads(Path(__file__).with_name('INVALID.json').read_text()))
