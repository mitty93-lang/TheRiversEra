from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json
import subprocess
import sys
import unittest

import retainbuffer as r
HERE=Path(__file__).resolve().parent

def saturation_reference(rows, cap):
    """Independently propagate intervals of possible initial states."""
    for branches in product((False,True),repeat=len(rows)):
        lo,hi=F(0),F(cap)
        a=F(1); b=F(0)
        for (ret,d), clipped in zip(rows,branches):
            a=ret*a; b=ret*b+d
            if clipped:
                if a:lo=max(lo,(cap-b)/a)
                elif b<cap:break
                a,b=F(0),F(cap)
            else:
                if a:
                    lo=max(lo,-b/a)
                    hi=min(hi,(cap-b)/a)
                elif b<0 or b>cap:break
            if lo>hi:break
        else:
            if a==1:
                if b==0:return True
            elif lo<=b/(1-a)<=hi:
                return True
    return False

class RetainBuffer(unittest.TestCase):
    def setUp(self):
        self.spec=json.loads((HERE/"EXAMPLE.json").read_text())

    def test_exhaustive_independent_saturation_branches(self):
        checked=0
        for a in product((F(1,2),F(1)),repeat=3):
            for d in product(range(-2,3),repeat=3):
                rows=list(zip(a,d))
                for cap in range(5):
                    self.assertEqual(saturation_reference(rows,cap),r.periodic(rows,cap)["feasible"],(rows,cap))
                    checked+=1
        self.assertEqual(5000,checked)

    def test_nasa_timing_fixture_against_analytic_energy_balance(self):
        a=F(199,200)
        # At the boundary load exceeds 600 W, so the charge cap is inactive.
        # In two intervals the minimum initial sunlight state is zero. The
        # charged amount after sunlight, retained during eclipse, meets draw.
        fixed=1200*3300*F(9,10)*a
        slope=3300*F(9,10)*a+2100/F(9,10)
        boundary=int(fixed/slope*1000)
        got=r.solve(self.spec)
        self.assertEqual(670547,boundary)
        self.assertEqual(boundary,got["maximum_load_mw"])
        self.assertFalse(got["next"]["feasible"])

    def test_retention_one_matches_eclipsebuffer_reference(self):
        for s in self.spec["segments"]:s[2]=1
        self.assertEqual(672030,r.solve(self.spec)["maximum_load_mw"])

    def test_reserve_and_discharge_rating_can_bind(self):
        self.spec["capacity_j"]=1000000
        self.spec["discharge_w"]=150
        got=r.solve(self.spec)
        self.assertEqual(150000,got["maximum_load_mw"])
        self.assertEqual("discharge_rating",got["next"]["reason"])
        self.spec["capacity_j"]=self.spec["reserve_j"]
        self.assertEqual(0,r.solve(self.spec)["maximum_load_mw"])

    def test_exact_cli_example(self):
        p=subprocess.run([sys.executable,"-I","-B",str(HERE/"retainbuffer.py"),str(HERE/"EXAMPLE.json")],capture_output=True)
        self.assertEqual(0,p.returncode,p.stderr)
        self.assertEqual((HERE/"EXAMPLE-RESULT.json").read_bytes(),p.stdout)

    def test_cli_invalid(self):
        p=subprocess.run([sys.executable,"-I","-B",str(HERE/"retainbuffer.py"),str(HERE/"INVALID.json")],capture_output=True)
        self.assertEqual(2,p.returncode)
        self.assertIn(b"invalid duration, generation or retention",p.stderr)
