import json,math,unittest
from random import Random
from pathlib import Path
from tetherinfluence import solve

def direct(cfg):
    seg=cfg['segments'];events=sorted(set([r[0] for r in seg]+[r[0] for r in cfg['loads']]+[0]))
    t=cfg['anchor_n'];m=0.
    for i,x in enumerate(events):
      t+=sum(p for pos,p in cfg['loads'] if pos==x)
      if i==len(events)-1:break
      end=events[i+1];b,rho,sigma,g=next(r for r in seg if r[0]>x)
      h=(end-x)/800
      for j in range(800):
        k=rho/sigma
        a=k*t; b=k*(t+h*g*a/2); c=k*(t+h*g*b/2);d=k*(t+h*g*c)
        change=h*(a+2*b+2*c+d)/6
        m+=change;t+=g*change
    return t,m

class Tests(unittest.TestCase):
 def test_random_and_interfaces(self):
    rng=Random(1740)
    for _ in range(100):
      cfg=dict(anchor_n=100,segments=[[1000,1700,2e6,rng.randrange(-9,10)],
           [2000,2000,3e6,rng.randrange(-9,10)]],
           loads=[[x,rng.randrange(0,100)] for x in (0,150,1000,1000,1432,2000)])
      t,m=direct(cfg);r=solve(cfg)
      self.assertTrue(math.isclose(r['terminal_n'],t,rel_tol=5e-8))
      self.assertTrue(math.isclose(r['modeled_mass_kg'],m,rel_tol=5e-8))
      self.assertEqual(r['loads'][2]['terminal_n_per_n'],r['loads'][3]['terminal_n_per_n'])
      self.assertEqual(r['loads'][-1]['mass_kg_per_n'],0)
 def test_zero_and_negative(self):
    r=solve(dict(anchor_n=10,segments=[[10,1000,1e6,0]],loads=[[4,5]]))
    self.assertAlmostEqual(r['modeled_mass_kg'],.13);self.assertEqual(r['terminal_n'],15)
    r=solve(dict(anchor_n=10,segments=[[1000,1000,1e6,-1]],loads=[[0,1],[500,1]]))
    self.assertLess(r['loads'][0]['terminal_n_per_n'],r['loads'][1]['terminal_n_per_n'])
    self.assertGreater(r['loads'][0]['mass_kg_per_n'],r['loads'][1]['mass_kg_per_n'])
 def test_bad(self):
    with self.assertRaises(ValueError):solve(json.loads(Path(__file__).with_name('INVALID.json').read_text()))
