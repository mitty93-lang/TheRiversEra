from itertools import product
from pathlib import Path
import json,unittest
from fractions import Fraction as F
from eclipsebuffer import dispatch,solve

class Tests(unittest.TestCase):
 def test_nasa_fixture(self):
    p=Path(__file__).with_name('EXAMPLE.json')
    r=solve(json.loads(p.read_text()))
    # Analytic cycle upper bound: load*(3300*.81+2100)<=1200*3300*.81.
    self.assertEqual(r['maximum_grid_load_mw'],int(F(1200*2673,4773)*1000))
    self.assertFalse(r['trial']['feasible'])
    self.assertEqual(r['next_grid_point']['reason'],'cycle energy deficit')
 def test_independent_reachability(self):
    for gens in product(range(4),repeat=3):
     for load,cap,rate in product(range(3),range(4),range(1,3)):
      steps=[2*min(g-load,rate) if g>=load else 8*(g-load) for g in gens]
      possible=False
      if all(load-g<=rate for g in gens):
       for start in range(cap+1):
        reachable={start}
        for d in steps:
         reachable={z for v in reachable for z in (range(min(cap,v+d)+1) if d>=0 else [v+d]) if z>=0}
        possible|=start in reachable
      got=dispatch([(4,g) for g in gens],load,cap,rate,rate,F(1,2),F(1,2))
      self.assertEqual(got['feasible'],possible)
 def test_ideal_and_constraints(self):
    r=dispatch([(1,0),(1,6),(1,0)],2,4,99,99,F(1),F(1))
    self.assertEqual(r['required_j'],4)
    self.assertEqual(dispatch([(1,0),(1,4)],2,4,99,1,F(1),F(1))['reason'],'discharge power')
    self.assertEqual(dispatch([(1,0),(1,4)],2,1,99,99,F(1),F(1))['reason'],'usable capacity')
    self.assertEqual(dispatch([(1,10),(1,0)],1,3,2,2,F(1),F(1))['intervals'][0]['curtailed_j'],8)
