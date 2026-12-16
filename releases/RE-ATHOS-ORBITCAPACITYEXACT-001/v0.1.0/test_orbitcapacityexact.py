from fractions import Fraction as F
from itertools import product
import subprocess
import sys
import unittest
from pathlib import Path
from orbitcapacityexact import solve

HERE=Path(__file__).resolve().parent


def eligible(spec,cap):
    # The test inputs use integer edge durations/generation and half-unit
    # load. Explore the exact finite graph of doubled storage states.
    load2=int(2*F(spec["load"]))
    start=(spec["start"],cap); covered={start};todo=[start]
    while todo:
        node,charge=todo.pop()
        for a,b,t,g in spec["edges"]:
            if a!=node:continue
            after=charge+2*g-load2*t
            if after<0:return False
            state=b,min(cap,after)
            if state not in covered:
                covered.add(state);todo.append(state)
    return True


def witness(spec,indices,closed):
    if not indices:return F(0)
    rows=[spec["edges"][i] for i in indices]
    for a,b in zip(rows,rows[1:]):
        if a[1]!=b[0]:raise AssertionError("disconnected witness")
    if closed and rows[0][0]!=rows[-1][1]:raise AssertionError("not a closed walk")
    return sum(F(spec["load"])*t-g for _,_,t,g in rows)


class Tests(unittest.TestCase):
    def test_exhaustive_exact_forward_state_oracle(self):
        games=0; feasible=0; infinite=0
        topologies=[
            [(0,1,1),(1,2,2),(2,0,1)],
            [(0,1,1),(1,2,2),(1,1,1),(2,0,2)],
            [(0,1,1),(0,1,2),(1,2,2)],
            [(0,1,2),(1,2,2),(2,1,1),(2,2,2)],
        ]
        for topo in topologies:
            for energy in product((0,1,3),repeat=3):
                for load in ("0","1/2","3/2"):
                    spec={"load":load,"start":0,"node_count":3,
                          "edges":[list(row)+[energy[i%3]] for i,row in enumerate(topo)]}
                    result=solve(spec)
                    # Every simple route uses fewer than n edges, and two
                    # times its maximum per-edge deficit is at most 6 here.
                    vals=[cap for cap in range(19) if eligible(spec,cap)]
                    games+=19
                    if vals:
                        feasible+=1
                        amount=F(result["minimum_usable_capacity"])
                        self.assertEqual(amount,F(min(vals),2))
                        self.assertEqual(witness(spec,result["critical_walk"],False),amount)
                        self.assertIsNone(result["draining_cycle"])
                    else:
                        infinite+=1
                        self.assertIsNone(result["minimum_usable_capacity"])
                        cyc=result["draining_cycle"]
                        exact=witness(spec,cyc["edge_indices"],True)
                        self.assertEqual(F(cyc["deficit"]),exact)
                        self.assertGreater(exact,0)
        self.assertEqual(games,6156)
        self.assertEqual((feasible,infinite),(218,106))

    def test_unreachable_cycles_and_rational_timing(self):
        guarded={"load":"2/3","start":0,"node_count":3,"edges":[[0,1,"1/2",0],[2,2,1,0]]}
        out=solve(guarded)
        self.assertEqual(out["minimum_usable_capacity"],"1/3")
        guarded["edges"]=[]
        self.assertEqual(solve(guarded)["minimum_usable_capacity"],"0")

    def test_large_graph_without_path_enumeration(self):
        n=64
        spec={"load":1,"node_count":n,"start":0,
              "edges":[[i,j,1,1] for i in range(n) for j in range(i+1,min(n,i+13))]}
        self.assertEqual(solve(spec)["minimum_usable_capacity"],"0")
        spec["edges"].append([n-1,n-1,1,0])
        self.assertEqual(solve(spec)["draining_cycle"]["deficit"],"1")

    def test_isolated_cli(self):
        cli=[sys.executable,"-I","-B","orbitcapacityexact.py"]
        out=subprocess.check_output(cli+["EXAMPLE.json"],cwd=HERE)
        self.assertEqual(out,(HERE/"EXAMPLE-RESULT.json").read_bytes())
        failed=subprocess.run(cli+["INVALID.json"],cwd=HERE,capture_output=True)
        self.assertEqual(failed.returncode,2)
        self.assertIn(b"duration must be positive",failed.stderr)
