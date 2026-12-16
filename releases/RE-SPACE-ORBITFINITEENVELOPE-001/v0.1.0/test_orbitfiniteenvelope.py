import itertools
import json
from fractions import Fraction as F
from pathlib import Path
import subprocess
import sys
import unittest

from orbitfiniteenvelope import solve

HERE = Path(__file__).parent


def all_routes(edges, source, horizon):
    yield ()
    for a,b,t,g in edges:
        if a == source and t <= horizon:
            for tail in all_routes(edges,b,horizon-t):
                yield ((t,F(g)),)+tail


def direct_pass(routes, load, cap):
    # Independent chronological single-trace battery state, initially full.
    for route in routes:
        stored = cap
        for t, g in route:
            stored = min(cap, stored + g - t*load)
            if stored < 0:
                return False
    return True


class EnvelopeTests(unittest.TestCase):
    def test_exhaustive_forward_state(self):
        checks = 0
        for p, q, r, s, h in itertools.product(range(3),range(3),range(3),range(2),range(5)):
            edges = [[0,0,2,p],[0,1,1,q],[1,0,1,r],[1,1,1+s,"1/2"],
                     [2,2,1,0]]
            routes = tuple(all_routes(edges,0,h))
            sample = {"node_count":3,"start":0,"horizon_s":h,"load_w":"0","edges":edges}
            curve = solve(sample)["curve"]
            probes = {F(i,4) for i in range(13)}
            for row in curve:
                cut = F(row["from_load_w"])
                probes.update((cut, cut+F(1,97), max(F(0), cut-F(1,97))))
            for load in probes:
                sample["load_w"] = str(load)
                out = solve(sample)
                capacity = F(out["minimum_usable_capacity_j"])
                self.assertTrue(direct_pass(routes,load,capacity))
                if capacity:
                    # All trace energy terms lie on the 1/(2*load.denominator) grid.
                    self.assertFalse(direct_pass(routes,load,capacity-F(1,2*load.denominator)))
                active=max((row for row in curve if F(row["from_load_w"])<=load),
                           key=lambda row:F(row["from_load_w"]))
                self.assertEqual(capacity, active["duration_s"]*load-F(active["generated_j"]))
                checks += 1
        print(f"independent exact forward-state load checks: {checks}")

    def test_routes_and_breakpoints(self):
        out = solve(json.loads((HERE/"EXAMPLE.json").read_text()))
        self.assertEqual([r["from_load_w"] for r in out["curve"]],["0","2","3"])
        self.assertEqual(out["critical_walk"],[0])
        self.assertEqual(out["minimum_usable_capacity_j"],"7/2")

    def test_horizon_zero_and_zero_generation(self):
        inp={"start":0,"node_count":1,"horizon_s":0,"load_w":"1","edges":[[0,0,1,0]]}
        self.assertEqual(solve(inp)["minimum_usable_capacity_j"],"0")
        inp["horizon_s"]=128
        self.assertEqual(solve(inp)["curve"],[{"from_load_w":"0","duration_s":128,"generated_j":"0","walk":[0]*128}])

    def test_cli_exact_fixture_and_invalid(self):
        exe=[sys.executable,"-I",str(HERE/"orbitfiniteenvelope.py")]
        result=subprocess.run(exe+[str(HERE/"EXAMPLE.json")],capture_output=True,check=True)
        self.assertEqual(result.stdout,(HERE/"EXAMPLE-RESULT.json").read_bytes())
        result=subprocess.run(exe+[str(HERE/"INVALID.json")],capture_output=True)
        self.assertEqual(result.returncode,2)
        self.assertFalse(result.stdout)


if __name__ == "__main__":
    unittest.main()
