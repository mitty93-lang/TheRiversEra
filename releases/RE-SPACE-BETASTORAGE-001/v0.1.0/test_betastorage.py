from fractions import Fraction as F
from pathlib import Path
from math import cos,sin,radians,pi,sqrt
import json,unittest
from betastorage import solve,geometry,R
def ray(h,b,t):
    radius=R+1000*h
    # Ray in +x from a perpendicular-plane parametrization of the orbit.
    x=-radius*cos(t)*cos(radians(b))
    y=radius*sin(t)
    z=radius*cos(t)*sin(radians(b))
    discr=R*R-y*y-z*z
    return discr>0 and -x-sqrt(discr)>0
class Cases(unittest.TestCase):
 def test_ray(self):
    for h in (150,400,800,1200,2000):
      for b in (0,30,45,60,65,70,80,90):
       p,e,c=geometry(h,b)
       lo,hi=0,pi/2
       for i in range(55):
        z=(lo+hi)/2
        if ray(h,b,z):lo=z
        else:hi=z
       self.assertAlmostEqual(e,p*(lo+hi)/(2*pi),places=7)
       self.assertEqual(geometry(h,-b)[1],e)
       self.assertEqual(geometry(h,c+1e-5)[1],0)
 def test_engineering(self):
    x=json.loads(Path(__file__).with_name('EXAMPLE.json').read_text());a,b,c,*_=solve(x)['cases']
    self.assertAlmostEqual(a['shadow_ms']/60000,36.11,places=2)
    self.assertLess(a['maximum_grid_load_mw'],b['maximum_grid_load_mw'])
    self.assertEqual(c['maximum_grid_load_mw'],1200000)
    x['storage'].update(eta_charge=1,eta_discharge=1,charge_w=3000,discharge_w=3000,capacity_j=20_000_000)
    r=solve(x)['cases'][0]
    self.assertEqual(r['maximum_grid_load_mw'],int(F(1200000*r['sunlight_ms'],r['period_ms'])))
    x['storage']['charge_w']=0
    self.assertEqual(solve(x)['cases'][0]['maximum_grid_load_mw'],0)
 def test_invalid(self):
    with self.assertRaises(ValueError):solve(json.loads(Path(__file__).with_name('INVALID.json').read_text()))
