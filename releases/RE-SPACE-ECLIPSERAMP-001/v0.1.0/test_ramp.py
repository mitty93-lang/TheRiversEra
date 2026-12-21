"""CLI-based fixture regressions with an independent rectangular integral."""
import json, math, subprocess, sys, unittest

def cli(*args):
    return subprocess.run([sys.executable,"-I","-B","ramp.py","EXAMPLE.json",*args],capture_output=True,text=True,check=False)

def interval(load,ramp,charge):
    step=.0001 if ramp==30 else .0005
    def pow_at(t):
        if ramp==0: return 1200
        return 1200*min(1,t/ramp,(3300-t)/ramp)
    a=b=d=e=0.
    # Integrate only changing segments numerically; handle flat regions exactly.
    for j in range(round(ramp/step)):
        x,y=pow_at(j*step),pow_at((j+1)*step)
        a+=min(charge,max(0,x-load));b+=min(charge,max(0,y-load))
        d+=max(0,load-x);e+=max(0,load-y)
    full=(3300-2*ramp)*min(charge,max(0,1200-load))
    dark=2100*load
    return .9*(full+2*a*step)-(dark+2*d*step)/.9,.9*(full+2*b*step)-(dark+2*e*step)/.9,(dark+2*d*step)/.9

class Qualification(unittest.TestCase):
    def test_analytic_grid_against_numeric_intervals(self):
        for t,c,expected in ((0,600,672030),(30,600,665480),(60,600,658947),(120,600,645931),(300,600,607266),(600,750,543953),(60,450,552042)):
            with self.subTest(t=t,c=c):
                run=cli("--ramp",str(t),"--charge-w",str(c))
                self.assertEqual(run.returncode,0,run.stderr)
                data=json.loads(run.stdout)
                self.assertEqual(data["sustained_mw"],expected)
                self.assertEqual(data["next_infeasible_mw"],expected+1)
                low,_,need=interval(expected/1000,t,c)
                _,high,_=interval((expected+1)/1000,t,c)
                self.assertGreaterEqual(low,-1e-6)
                self.assertLess(high,0)
                self.assertLessEqual(need,1_800_000)
    def test_invalid_ramp_and_charge_are_held(self):
        for args in (("--ramp","2000"),("--ramp","-1"),("--charge-w","-10")):
            with self.subTest(args=args):self.assertEqual(cli(*args).returncode,2)
if __name__=="__main__": unittest.main()
