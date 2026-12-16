from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import unittest

from paramorbit import solve

HERE=Path(__file__).resolve().parent


def enumerate_paths(case,params):
    """Independent exact calculation over individual complete paths."""
    table={}
    for a,b,d,k,m in case["outcomes"]:
        table.setdefault(a,[]).append((b,d,F(k),F(m)))
    def scan(node,remaining,t,mass,failed):
        if t==case["steps"]:
            return mass if failed else F(0)
        return sum((scan(nxt,min(case["capacity_j"],remaining-d),
                         t+1,mass*(a+b*params[t]),failed or d>remaining)
                    for nxt,d,a,b in table[node]),F(0))
    return scan(case["start"],case["capacity_j"],0,F(1),False)


def independently_find_extrema(case):
    lo,hi=map(F,case["interval"])
    def v(p,q):return enumerate_paths(case,(p,q))
    # A separate interpolating calculation, never extracting solver coefficients.
    e=v(F(0),F(0))
    m=v(F(1,2),F(1,2))
    f=v(F(1),F(1))
    square=2*(f+e-2*m)
    line=f-e-square
    candidates={lo,hi}
    if square and lo < -line/(2*square) < hi:candidates.add(-line/(2*square))
    fixed=[v(p,p) for p in candidates]
    by_time=[v(p,q) for p,q in product((lo,hi),repeat=2)]
    return (e,line,square),(min(fixed),max(fixed)),(min(by_time),max(by_time))


class ParamOrbitTests(unittest.TestCase):
    def test_independent_weighted_path_cases(self):
        count=0
        for (a,b),(c,d),draws,h,cap,(lo,hi) in product(
                [(0,1),(1,-1),(0,0),(1,0),(F(1,3),F(1,2))],
                [(0,1),(1,-1),(0,0),(1,0),(F(1,3),F(1,2))],
                [(-1,2,-2,1),(1,0,0,1),(0,0,1,2)],range(3),range(3),
                [(F(0),F(1)),(F(1,4),F(3,4)),(F(1,2),F(1,2))]):
            case={"states":2,"start":0,"capacity_j":cap,"steps":h,
                  "interval":[str(lo),str(hi)],"outcomes":[
                  [0,0,draws[0],str(a),str(b)],[0,1,draws[1],str(1-a),str(-b)],
                  [1,0,draws[2],str(c),str(d)],[1,1,draws[3],str(1-c),str(-d)]]}
            result=solve(case)
            poly,fixed,timing=independently_find_extrema(case)
            self.assertEqual(tuple(map(F,result["fixed_polynomial"])),poly)
            self.assertEqual((F(result["fixed_risk"]["minimum"]),F(result["fixed_risk"]["maximum"])),fixed)
            self.assertEqual((F(result["by_step_risk"]["minimum"]),F(result["by_step_risk"]["maximum"])),timing)
            for p0,p1 in product({lo,(lo+hi)/2,hi},repeat=2):
                k,a1,b1,c1=map(F,result["by_step_polynomial"])
                self.assertEqual(k+a1*p0+b1*p1+c1*p0*p1,enumerate_paths(case,(p0,p1)))
            for side in ("minimum","maximum"):
                p=F(result["fixed_risk"][side+"_p"])
                self.assertEqual(enumerate_paths(case,(p,p)),F(result["fixed_risk"][side]))
                ps=tuple(map(F,result["by_step_risk"][side+"_p_by_step"]))
                self.assertEqual(enumerate_paths(case,ps),F(result["by_step_risk"][side]))
            count+=1
        self.assertEqual(count,2025)
        print(f"Independent exact weighted-path cases: {count}")

    def test_interior_witness_and_conservative_gap(self):
        x=json.loads((HERE/"EXAMPLE.json").read_text())
        r=solve(x)
        self.assertEqual(r["fixed_polynomial"],["0","1","-1"])
        self.assertEqual(r["interior_stationary_p"],"1/2")
        self.assertEqual(r["fixed_risk"]["maximum"],"1/4")
        self.assertEqual(r["by_step_risk"]["maximum_p_by_step"],["1","0"])
        self.assertEqual(r["upper_relaxation_gap"],"3/4")
        x["interval"]=["3/4","1"]
        r=solve(x)
        self.assertIsNone(r["interior_stationary_p"])
        self.assertEqual(r["fixed_risk"]["maximum_p"],"3/4")

    def test_validation_inside_restricted_domain(self):
        x={"states":1,"start":0,"capacity_j":0,"steps":1,"interval":["1/4","3/4"],
           "outcomes":[[0,0,1,"-1/2",2],[0,0,0,"3/2",-2]]}
        self.assertEqual(solve(x)["fixed_risk"]["maximum"],"1")
        x["interval"]=[0,1]
        with self.assertRaises(ValueError):solve(x)

    def test_cli_rejection_and_exact_output(self):
        exe=[sys.executable,"-B","-I",str(HERE/"paramorbit.py")]
        good=subprocess.run(exe+[str(HERE/"EXAMPLE.json")],capture_output=True,check=True)
        self.assertEqual(good.stdout,(HERE/"EXAMPLE-RESULT.json").read_bytes())
        bad=subprocess.run(exe+[str(HERE/"INVALID.json")],capture_output=True)
        self.assertFalse(bad.stdout);self.assertEqual(bad.returncode,2)

if __name__=="__main__":unittest.main()
