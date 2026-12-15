from pathlib import Path
import json,unittest,math
from tethersegments import solve,MU,OMEGA,R,MATERIALS

def integrate(a,b,start,rho,sigma):
    n=4096;h=(b-a)/n; t=start;m=0.0
    def dr(r,u):return rho*u/sigma*(MU/r**2-OMEGA**2*r),rho*u/sigma
    for i in range(n):
      r=a+i*h
      k1,m1=dr(r,t)
      k2,m2=dr(r+h/2,t+h*k1/2)
      k3,m3=dr(r+h/2,t+h*k2/2)
      k4,m4=dr(r+h,t+h*k3)
      t+=h*(k1+2*k2+2*k3+k4)/6;m+=h*(m1+2*m2+2*m3+m4)/6
    return t,m
class TetherTests(unittest.TestCase):
 def test_independent_rk4(self):
    p=Path(__file__).with_name('EXAMPLE.json')
    d=json.loads(p.read_text())
    for case in solve(d)['scenarios']:
      t=d['anchor_tension_n'];a=R
      for measured,x in zip(case['segments'],d['segments']):
        b=R+1000*x['top_altitude_km'];rho,strength=MATERIALS[x['material']]
        t0=t+x['entry_payload_n'];sigma=strength/case['safety_factor']
        t,m=integrate(a,b,t0,rho,sigma)
        for k,g in [('base_tension_n',t0),('top_tension_n',t),('mass_kg',m)]:
          self.assertTrue(math.isclose(measured[k],g,rel_tol=2e-6),(k,measured[k],g))
        self.assertAlmostEqual(measured['base_area_m2']*sigma/t0,1)
        a=b
 def test_homogeneous_split_and_payload(self):
    def part(z,j=0):return dict(top_altitude_km=z,material='t1100g',entry_payload_n=j)
    def run(s):return solve(dict(anchor_tension_n=1000,safety_factors=[2],segments=s))['scenarios'][0]
    a=run([part(500)]);b=run([part(250),part(500)])
    self.assertTrue(math.isclose(a['tether_mass_kg'],b['tether_mass_kg'],rel_tol=1e-10))
    self.assertTrue(math.isclose(a['top_tension_n'],b['top_tension_n'],rel_tol=1e-12))
    c=run([part(250),part(500,50)])
    self.assertAlmostEqual(c['segments'][1]['base_tension_n']-c['segments'][0]['top_tension_n'],50)
    self.assertGreater(c['tether_mass_kg'],b['tether_mass_kg'])
 def test_invalid(self):
    with self.assertRaises(ValueError):
      solve(json.loads(Path(__file__).with_name('INVALID.json').read_text()))
