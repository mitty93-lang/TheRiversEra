from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json
import subprocess
import sys
import unittest

import orbitgraphreserve as g

HERE=Path(__file__).resolve().parent

def oracle(graph,bins,unit):
    """Independent game: enumerate every discretionary grid charge at each segment."""
    nodes={"A","B"}
    viable={n:set(range(bins+1)) for n in nodes}
    def reach(s,steps):
        curr={s}
        for a,d in steps:
            nxt=set()
            for b in curr:
                end=a*b+d/unit
                if end>=0:
                    k=min(bins,end//1)
                    # Only positive storage-side additions may be rejected.
                    bottom=min(k,a*b//1) if d>=0 else k
                    nxt.update(range(bottom,k+1))
            curr=nxt
        return curr
    while True:
        next_={n:{s for s in viable[n] if all(reach(s,steps)&viable[m]
                        for f,m,steps in graph if f==n)} for n in nodes}
        if next_==viable:
            return {n:min(v) if v else bins+1 for n,v in viable.items()}
        viable=next_

class OrbitGraph(unittest.TestCase):
    def test_independent_games_and_viability_thresholds(self):
        checks=0
        for d0,d1,d2,loss in product((-2,0,2),(-2,0,2),(-2,0,2),(F(1,2),F(1))):
            for switches,cap,unit in product((False,True),range(4),(F(1),F(1,2))):
                graph=[("A","B",[(loss,F(d0)),(F(1),F(d1))]),("B","A",[(F(1),F(d2))])]
                if switches:
                    graph.append(("A","A",[(F(1),F(d2))]))
                    graph.append(("B","B",[(loss,F(d1))]))
                got,_,_=g.invariant(graph,cap,unit)
                self.assertEqual(oracle(graph,cap,unit),got)
                checks+=1
        self.assertEqual(864,checks)

    def test_same_grid_constrained_and_arbitrary(self):
        spec=json.loads((HERE/"EXAMPLE.json").read_text())
        calc=g.solve(spec)
        self.assertEqual(3700,calc["maximum_load_mw"])
        self.assertEqual("37/10",calc["maximum"]["minimum_usable_j"]["A"])
        self.assertFalse(calc["next"]["feasible"])
        x,y=spec["edges"]
        unconstrained=spec|{"edges":[e|{"id":e["id"]+"-at-"+n,"from":n,"to":"A"}
                                    for n in ("A","B") for e in (x,y)]}
        self.assertEqual(3600,g.solve(unconstrained)["maximum_load_mw"])

    def test_unreachable_bad_node_does_not_poison_start(self):
        r=[("A","A",[(F(1),F(0))]),("B","B",None)]
        self.assertEqual({"A":0,"B":5},g.invariant(r,4,F(1))[0])

    def test_invalid_node_and_limit(self):
        invalid=json.loads((HERE/"INVALID.json").read_text())
        with self.assertRaisesRegex(ValueError,"terminal node"):
            g.solve(invalid)
        invalid["capacity_j"]=2048
        with self.assertRaisesRegex(ValueError,"grid exceeds"):
            g.solve(invalid)

    def test_actual_cli(self):
        proc=subprocess.run([sys.executable,"-I","-B",str(HERE/"orbitgraphreserve.py"),str(HERE/"EXAMPLE.json")],capture_output=True)
        self.assertEqual(0,proc.returncode,proc.stderr)
        self.assertEqual((HERE/"EXAMPLE-RESULT.json").read_bytes(),proc.stdout)

    def test_nasa_timing_example_and_neighboring_grid_rejection(self):
        spec=json.loads((HERE/"NASA-TIMING.json").read_text())
        answer=g.solve(spec)
        self.assertEqual(json.loads((HERE/"NASA-RESULT.json").read_text()),answer)
        self.assertEqual(641077,answer["maximum_load_mw"])
        self.assertEqual({"A":"0","B":"150000"},answer["maximum"]["minimum_usable_j"])
        self.assertFalse(answer["next"]["feasible"])
