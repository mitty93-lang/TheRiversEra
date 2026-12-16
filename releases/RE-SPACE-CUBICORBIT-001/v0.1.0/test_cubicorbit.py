from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import unittest

from cubicorbit import solve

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


class CubicOrbitTests(unittest.TestCase):
    def test_exact_weighted_paths_and_nested_enclosure(self):
        n=0
        for (a,b),(c,d),draws,h,cap,(lo,hi) in product(
                [(0,1),(1,-1),(0,0),(1,0),(F(1,3),F(1,2))],
                [(0,1),(1,-1),(0,0),(1,0),(F(1,3),F(1,2))],
                [(-1,2,-2,1),(1,0,0,1)],range(4),range(3),
                [(F(0),F(1)),(F(1,4),F(3,4))]):
            rows=[[0,0,draws[0],str(a),str(b)],[0,1,draws[1],str(1-a),str(-b)],
                  [1,0,draws[2],str(c),str(d)],[1,1,draws[3],str(1-c),str(-d)]]
            base={"states":2,"start":0,"capacity_j":cap,"steps":h,"depth":0,"risk_limit":"1/2",
                  "interval":[str(lo),str(hi)],"outcomes":rows}
            all_paths=tuple(paths(rows,0,h))
            coarse=solve(base)
            base["depth"]=3
            fine=solve(base)
            fmin=list(map(F,fine["minimum_enclosure"]));fmax=list(map(F,fine["maximum_enclosure"]))
            cmin=list(map(F,coarse["minimum_enclosure"]));cmax=list(map(F,coarse["maximum_enclosure"]))
            self.assertTrue(cmin[0]<=fmin[0]<=fmin[1]<=cmin[1])
            self.assertTrue(cmax[0]<=fmax[0]<=fmax[1]<=cmax[1])
            poly=list(map(F,fine["risk_polynomial"]))
            for i in range(9):
                p=lo+(hi-lo)*F(i,8);actual=risk(all_paths,cap,p)
                self.assertEqual(actual,sum(v*p**j for j,v in enumerate(poly)))
                self.assertLessEqual(fmin[0],actual);self.assertLessEqual(actual,fmax[1])
            self.assertEqual(risk(all_paths,cap,F(fine["minimum_sample_p"])),fmin[1])
            self.assertEqual(risk(all_paths,cap,F(fine["maximum_sample_p"])),fmax[0])
            n+=1
        self.assertEqual(n,1200)
        print(f"Independent exact weighted-path cases: {n}")

    def test_known_cubic_and_three_decisions(self):
        x=json.loads((HERE/"EXAMPLE.json").read_text())
        self.assertEqual(solve(x)["risk_polynomial"],["0","0","1","-1"])
        y=solve(x);a,b=map(F,y["maximum_enclosure"])
        self.assertLess(a,F(4,27));self.assertLess(F(4,27),b)
        self.assertEqual(b-a,F(57,16777216))
        self.assertEqual(y["decision"],"certified_at_or_below")
        x["depth"]=0
        self.assertEqual(solve(x)["decision"],"unresolved")
        x.update(depth=8,risk_limit="7/50")
        self.assertEqual(solve(x)["decision"],"witness_exceeds")

    def test_degenerate_interval_and_zero_horizon(self):
        x=json.loads((HERE/"EXAMPLE.json").read_text())
        x["interval"]=["2/3","2/3"]
        self.assertEqual(solve(x)["maximum_enclosure"],["4/27","4/27"])
        self.assertEqual(solve(x)["subintervals"],1)
        x["steps"]=0
        self.assertEqual(solve(x)["maximum_enclosure"],["0","0"])

    def test_isolated_cli_exact_bytes_and_depth_guard(self):
        exe=[sys.executable,"-B","-I",str(HERE/"cubicorbit.py")]
        good=subprocess.run(exe+[str(HERE/"EXAMPLE.json")],capture_output=True,check=True)
        self.assertEqual(good.stdout,(HERE/"EXAMPLE-RESULT.json").read_bytes())
        bad=subprocess.run(exe+[str(HERE/"INVALID.json")],capture_output=True)
        self.assertFalse(bad.stdout);self.assertEqual(bad.returncode,2)
        x=json.loads((HERE/"EXAMPLE.json").read_text())
        x["depth"]=11
        with self.assertRaises(ValueError):solve(x)

if __name__=="__main__":unittest.main()
