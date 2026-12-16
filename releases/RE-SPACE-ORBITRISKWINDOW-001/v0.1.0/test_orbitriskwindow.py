from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import unittest

from orbitriskwindow import solve

HERE=Path(__file__).resolve().parent


def paths(rows,start,n):
    if not n:
        yield ()
    else:
        for a,b,d,c,m in rows:
            if a==start:
                for suffix in paths(rows,b,n-1):
                    yield ((d,F(c),F(m)),)+suffix


def risk(paths,cap,p):
    lost=F(0)
    mass=F(0)
    for trace in paths:
        prob=F(1);e=cap;failed=False
        for d,c,m in trace:
            failed |= e<d
            e=min(cap,e-d)
            prob*=c+m*p
        mass+=prob
        if failed:lost+=prob
    assert mass==1
    return lost


class WindowTests(unittest.TestCase):
    def test_independent_weighted_paths_and_refinement(self):
        count=0
        for (a,b),(c,d),draws,h,cap,(lo,hi) in product(
                [(0,1),(1,-1),(0,0),(1,0),(F(1,3),F(1,2))],
                [(0,1),(1,-1),(0,0),(1,0),(F(1,3),F(1,2))],
                [(-1,2,-2,1),(1,0,0,1)],range(4),range(3),
                [(F(0),F(1)),(F(1,4),F(3,4))]):
            rows=[[0,0,draws[0],str(a),str(b)],[0,1,draws[1],str(1-a),str(-b)],
                  [1,0,draws[2],str(c),str(d)],[1,1,draws[3],str(1-c),str(-d)]]
            t=F((h+cap)%5,4)
            base={"states":2,"start":0,"capacity_j":cap,"steps":h,"depth":2,"risk_limit":str(t),
                  "interval":[str(lo),str(hi)],"outcomes":rows}
            route=tuple(paths(rows,0,h))
            coarse=solve(base);fine=solve(dict(base,depth=5))
            c1,c2=map(F,coarse["within_tolerance_length_enclosure"])
            f1,f2=map(F,fine["within_tolerance_length_enclosure"])
            self.assertTrue(c1<=f1<=f2<=c2)
            self.assertLessEqual(F(fine["unresolved_length"]),F(coarse["unresolved_length"]))
            for answer in (coarse,fine):
                cells=answer["partition"];last=lo
                for cell in cells:
                    l,r=map(F,cell["parameter_interval"]);self.assertEqual(last,l);last=r
                    a0,b0=map(F,cell["risk_enclosure"])
                    for p in (l,(l+r)/2,r):
                        actual=risk(route,cap,p)
                        self.assertTrue(a0<=actual<=b0)
                        if cell["status"]=="within_tolerance":self.assertLessEqual(actual,t)
                        elif cell["status"]=="above_tolerance":self.assertGreater(actual,t)
                self.assertEqual(last,hi)
                for p in answer["verified_sampled_equalities"]:
                    self.assertEqual(risk(route,cap,F(p)),t)
            count+=1
        self.assertEqual(count,1200)
        print(f"Independent exact weighted-path partitions: {count}")

    def test_known_cubic_window_and_exact_sampled_equality(self):
        x=json.loads((HERE/"EXAMPLE.json").read_text());r=solve(x)
        self.assertEqual(r["risk_polynomial"],["0","0","1","-1"])
        lo,hi=map(F,r["within_tolerance_length_enclosure"])
        # In this fixture the true safe length is (5-sqrt(5))/4; prove
        # containment by rational squaring without rounding the irrational root.
        self.assertGreaterEqual((5-4*lo)**2,5)
        self.assertLessEqual((5-4*hi)**2,5)
        self.assertEqual(r["verified_sampled_equalities"],["1/2"])
        self.assertEqual(r["unresolved_length"],"1/64")
        sharper=solve(dict(x,depth=9))
        self.assertLess(F(sharper["unresolved_length"]),F(r["unresolved_length"]))

    def test_boundary_tangent_and_degenerate_intervals(self):
        x={"states":3,"start":0,"capacity_j":0,"steps":2,"interval":[0,1],
           "risk_limit":"1/4","depth":2,
           "outcomes":[[0,1,0,0,1],[0,2,0,1,-1],[1,2,1,1,-1],[1,2,0,0,1],[2,2,0,1,0]]}
        r=solve(x)
        self.assertEqual(r["within_tolerance_length_enclosure"],["1","1"])
        self.assertIn("1/2",r["verified_sampled_equalities"])
        x["interval"]=["1/2","1/2"]
        r=solve(x)
        self.assertEqual(r["partition"][0]["status"],"within_tolerance")
        self.assertEqual(r["verified_sampled_equalities"],["1/2"])

    def test_actual_packaged_cli_and_depth_rejection(self):
        exe=[sys.executable,"-B","-I",str(HERE/"orbitriskwindow.py")]
        good=subprocess.run(exe+[str(HERE/"EXAMPLE.json")],capture_output=True,check=True)
        self.assertEqual(good.stdout,(HERE/"EXAMPLE-RESULT.json").read_bytes())
        bad=subprocess.run(exe+[str(HERE/"INVALID.json")],capture_output=True)
        self.assertFalse(bad.stdout);self.assertEqual(bad.returncode,2)

if __name__=="__main__":unittest.main()
