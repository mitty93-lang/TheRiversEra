from itertools import product
import math,unittest
from tetherinventory import solve
class Reference(unittest.TestCase):
    def test_independent_runge_kutta_enumeration(self):
        R=6378137.;mu=398600.435507e9;omega=math.tau/86164.09054
        mats={'t1100g':(1790,7e9),'zylon-hm':(1560,5.8e9)}
        for f,stock,limit in product((1.2,1.8),(0,80,130,250),(1e-7,.001)):
            c=dict(anchor_tension_n=1000,safety_factor=f,segments=[[40,0],[120,150],[250,250]],t1100g_limit_km=stock,maximum_area_m2=limit)
            opts=[]
            for plan in product(mats,repeat=3):
                x=R;t=1000;m=0;peak=0;used=0
                for (top,jump),label in zip(c['segments'],plan):
                    z=R+1000*top;t+=jump
                    if label=='t1100g':used+=(z-x)/1000
                    rho,s=mats[label];s/=f;g=rho/s;h=(z-x)/120
                    def v(r,t):return g*(mu/r**2-omega**2*r)*t,g*t
                    for i in range(120):
                        r=x+i*h;a,b=v(r,t);c1,d=v(r+h/2,t+h*a/2);e,c2=v(r+h/2,t+h*c1/2);f1,j=v(r+h,t+h*e)
                        t+=h*(a+2*c1+2*e+f1)/6;m+=h*(b+2*d+2*c2+j)/6
                    peak=max(peak,t/s);x=z
                if used<=stock and peak<=limit:opts.append((m,plan,t))
            r=solve(c);self.assertEqual(r['feasible'],bool(opts))
            if opts:
                m,plan,t=min(opts);self.assertEqual(tuple(r['materials']),plan);self.assertAlmostEqual(r['mass_kg'],m,places=4);self.assertAlmostEqual(r['terminal_force_n'],t,places=4)
