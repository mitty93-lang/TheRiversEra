from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json
import subprocess
import sys
import unittest
import orbitmenuguard as g

HERE=Path(__file__).resolve().parent

def viability_reference(sequences,cap):
    """Enumerate discretionary integral charge choices and the winning state set."""
    allowed=set(range(cap+1))
    def reachable(s, trace):
        curr={s}
        for net in trace:
            if net<0:
                curr={u+net for u in curr if u+net>=0}
            else:
                curr={v for u in curr for v in range(u,min(cap,u+net)+1)}
        return curr
    while True:
        stable={s for s in allowed if all(reachable(s,t)&allowed for t in sequences)}
        if stable==allowed:return stable
        allowed=stable

class OrbitMenu(unittest.TestCase):
    def test_independent_state_game_agrees(self):
        count=0
        for a,b,c,d in product((-2,-1,0,2),repeat=4):
            traces=((a,b),(c,d))
            rows=[(str(i),[(F(1),F(x)) for x in sequence]) for i,sequence in enumerate(traces)]
            for cap in range(5):
                want=viability_reference(traces,cap)
                got=g.assess(rows,F(cap))
                self.assertEqual(bool(want),got["feasible"],(traces,cap))
                if want:self.assertEqual(min(want),F(got["common_start_j"]))
                count+=1
        self.assertEqual(1280,count)

    def test_switching_can_be_stricter_than_separate_orbits(self):
        inp=json.loads((HERE/"EXAMPLE.json").read_text())
        overall=g.solve(inp)
        self.assertEqual(3600,overall["maximum_load_mw"])
        self.assertEqual("lossy",overall["next"]["profile"])
        self.assertEqual("switching_reserve_not_restored",overall["next"]["reason"])
        for p,value in zip(inp["profiles"],(4000,4500)):
            self.assertEqual(value,g.solve(dict(inp,profiles=[p]))["maximum_load_mw"])

    def test_nasa_timing_dim_orbit_analytic_upper_bound(self):
        inp=json.loads((HERE/"NASA-TIMING.json").read_text())
        # At the boundary the dim source charge cap does not bind.
        a=F(199,200)
        bound=1100*3300*F(9,10)*a/(3300*F(9,10)*a+2100/F(9,10))
        r=g.solve(inp)
        self.assertEqual(int(bound*1000),r["maximum_load_mw"])
        self.assertEqual(614668,r["maximum_load_mw"])
        self.assertEqual("dim",r["next"]["profile"])

    def test_exact_cli(self):
        for name,out in [("EXAMPLE.json","EXAMPLE-RESULT.json"),("NASA-TIMING.json","NASA-RESULT.json")]:
            r=subprocess.run([sys.executable,"-I","-B",str(HERE/"orbitmenuguard.py"),str(HERE/name)],capture_output=True)
            self.assertEqual(0,r.returncode,r.stderr)
            self.assertEqual((HERE/out).read_bytes(),r.stdout)

    def test_invalid_duration(self):
        r=subprocess.run([sys.executable,"-I","-B",str(HERE/"orbitmenuguard.py"),str(HERE/"INVALID.json")],capture_output=True)
        self.assertEqual(2,r.returncode)
        self.assertIn(b"same cycle duration",r.stderr)

    def test_discharge_and_capacity_distinct(self):
        self.assertEqual("discharge_rating",g.assess([("A",None)],F(2))["reason"])
        self.assertEqual("usable_capacity",g.assess([("A",[(F(1),F(-3))])],F(2))["reason"])
