from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import unittest

from orbitwalklimit import solve

HERE=Path(__file__).resolve().parent


def direct_viable(spec,load):
    """Explore every exactly reachable node/energy state, independently."""
    cap=spec["capacity"]*load.denominator
    initial=(spec["start"],cap)
    reached={initial}; stack=[initial]
    while stack:
        node,energy=stack.pop()
        for a,b,t,e in spec["edges"]:
            if a!=node:continue
            q=energy+e*load.denominator-t*load.numerator
            if q<0:return False
            nxt=b,min(cap,q)
            if nxt not in reached:
                reached.add(nxt);stack.append(nxt)
    return True


def direct_threshold(spec):
    reach_edges=[(t,e) for a,_,t,e in spec["edges"] if a==spec["start"]]
    if not reach_edges:return None,0
    # For integer input the first cap crossing has rational denominator at
    # most the total time of a simple walk/cycle. Select by reachable-state
    # simulation, not by enumerating path/cycle energy inequalities.
    upper=min(F(spec["capacity"]+e,t) for t,e in reach_edges)
    den=spec["node_count"]*max(t for _,_,t,_ in spec["edges"])
    vals=sorted({F(i,q) for q in range(1,den+1) for i in range(int(upper*q)+1)})
    good=[x for x in vals if direct_viable(spec,x)]
    return max(good),len(vals)


class Tests(unittest.TestCase):
    def test_direct_finite_state_oracle(self):
        tested=0
        topologies=[
          [(0,1,1),(1,2,2),(2,0,1)],
          [(0,1,1),(1,2,2),(1,1,1),(2,0,2)],
          [(0,1,1),(0,1,2),(1,2,2)],
          [(0,1,2),(1,2,2),(2,1,1),(2,2,2)],
        ]
        for topo in topologies:
            for powers in product((0,1,3),repeat=3):
                for cap in (0,2,4):
                    edges=[list(row)+[powers[i%3]] for i,row in enumerate(topo)]
                    spec={"capacity":cap,"start":0,"node_count":3,"edges":edges}
                    v,count=direct_threshold(spec);tested+=count
                    got=solve(spec)["maximum_sustainable_load"]
                    self.assertEqual(F(got),v)
                    self.assertTrue(direct_viable(spec,v))
                    self.assertFalse(direct_viable(spec,v+F(1,97)))
        self.assertEqual(tested,9936)

    def test_cycle_bound_and_ties(self):
        got=solve({"capacity":9,"start":0,"node_count":2,"edges":[[0,1,1,4],[1,0,2,2]]})
        self.assertEqual(got["maximum_sustainable_load"],"2")
        self.assertEqual(got["binding_constraints"],["simple_cycle"])
        self.assertEqual(got["cycle_bound"]["edge_indices"],[0,1])
        got=solve({"capacity":0,"start":0,"node_count":2,"edges":[[0,1,1,1],[1,1,1,1]]})
        self.assertEqual(got["binding_constraints"],["simple_path","simple_cycle"])

    def test_disconnected_timing_and_finite_stop(self):
        spec={"capacity":"1/2","start":0,"node_count":4,"edges":[[0,1,"1/2",0],[1,2,1,0],[3,3,1,0]]}
        got=solve(spec)
        self.assertEqual(got["maximum_sustainable_load"],"1/3")
        self.assertIsNone(got["cycle_bound"])
        self.assertEqual(got["reachable_nodes"],3)
        spec["start"]=2
        self.assertIsNone(solve(spec)["maximum_sustainable_load"])

    def test_isolated_cli(self):
        cmd=[sys.executable,"-I","-B","orbitwalklimit.py"]
        got=subprocess.check_output(cmd+["EXAMPLE.json"],cwd=HERE)
        self.assertEqual(got,(HERE/"EXAMPLE-RESULT.json").read_bytes())
        bad=subprocess.run(cmd+["INVALID.json"],cwd=HERE,capture_output=True)
        self.assertEqual(bad.returncode,2)
        self.assertIn(b"duration must be positive",bad.stderr)
