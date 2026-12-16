import itertools
import json
from fractions import Fraction as F
from pathlib import Path
import subprocess
import sys
import unittest
from orbitbracket import certificate,solve

ROOT=Path(__file__).resolve().parent

def oracle(edges,grid,up):
    nodes={v for _,a,b,_ in edges for v in (a,b)}
    data={n:[(b,r) for _,a,b,r in edges if a==n] for n in nodes}
    candidates=set(itertools.product(nodes,grid))
    def follow(rows,e):
        if rows is None:return None
        for a,d in rows:
            y=a*e+d
            if y<0:return None
            y=min(y,max(grid))
            e=(min(g for g in grid if g>=y) if up else max(g for g in grid if g<=y))
        return e
    while True:
        keep=set()
        for node,e in candidates:
            if all((dest,follow(rows,e)) in candidates for dest,rows in data[node]):
                keep.add((node,e))
        if keep==candidates:
            return {n:min((e for m,e in keep if m==n),default=None) for n in nodes}
        candidates=keep

class BracketTest(unittest.TestCase):
    def test_independent_viability_games(self):
        n=0
        graphs=[("AB","BA","AA"),("AA","AB","BB"),("AB","BA","BB")]
        edge_variants=[None,[(F(1),F(0))],[(F(1),F(-1,2))],
                       [(F(1,2),F(1)),(F(1),F(-1))],
                       [(F(1),F(2)),(F(1,2),F(-1,2))]]
        for types in itertools.product(edge_variants,repeat=3):
            for g in graphs:
                edges=[(str(i),e[0],e[1],r) for i,(e,r) in enumerate(zip(g,types))]
                for grid in [[F(0),F(1),F(2)],[F(0),F(1),F(2),F(5,2)]]:
                    for up in [False,True]:
                        ex=oracle(edges,grid,up)
                        result=certificate(edges,grid,up,"A")
                        self.assertEqual(result["least_energy_j"],{k:str(v) if v is not None else None for k,v in ex.items()})
                        self.assertEqual(result["feasible"],ex["A"] is not None)
                        n+=1
        self.assertEqual(n,1500)
    def test_exact_cyclic_balance(self):
        # No leakage; abundant room. Equal one-second segments: constant load = mean generation.
        z={"edges":[{"id":"first","from":"A","to":"B","segments":[[1,8,1]]},{"id":"second","from":"B","to":"A","segments":[[1,2,1]]}],"start":"A","energy_step_j":"1/100","capacity_j":10,"reserve_j":0,"charge_w":20,"discharge_w":20,"eta_charge":1,"eta_discharge":1}
        r=solve(z)
        self.assertGreaterEqual(r["upper_mw"],5000);self.assertEqual(r["lower_mw"],5000)
        self.assertEqual(r["grid_states"],1001)
    def test_reference_exact_switch_margin(self):
        # Edge A must start with L. With no clipping before B, after B the
        # full-round state is x/2 + 13 - 3L. For L > 26/7 the fixed point
        # drops below the required x >= L; clipping cannot improve it.
        # At 26/7, x=L and y=8-L are both inside the 10 J store.
        z=json.loads((ROOT/"EXAMPLE.json").read_text())
        exact=F(26000,7)//1
        for step in ["1/10","1/50","1/100"]:
            z["energy_step_j"]=step
            r=solve(z)
            self.assertLessEqual(r["lower_mw"],exact)
            self.assertGreaterEqual(r["upper_mw"],exact)
        self.assertEqual(exact,3714)
    def test_nested_grids_only_tighten(self):
        z=json.loads((ROOT/"EXAMPLE.json").read_text())
        results=[]
        for step in ["1/2","1/4","1/8","1/16","1/32"]:
            z["energy_step_j"]=step
            results.append(solve(z))
        self.assertTrue(all(a["lower_mw"]<=b["lower_mw"]<=b["upper_mw"]<=a["upper_mw"] for a,b in zip(results,results[1:])))
        self.assertLess(results[-1]["gap_mw"],results[0]["gap_mw"])
    def test_exact_at_generation_cap_with_nonuniform_last_bin(self):
        z={"edges":[{"id":"stay","from":"A","to":"A","segments":[[1,2,1]]}],"start":"A","energy_step_j":1,"capacity_j":"5/2","reserve_j":0,"charge_w":3,"discharge_w":3,"eta_charge":1,"eta_discharge":1}
        r=solve(z)
        self.assertEqual((r["status"],r["lower_mw"],r["upper_mw"],r["grid_states"]),("certified_exact",2000,2000,4))
        self.assertIn("reason",r["upper_exclusion"])
    def test_zero_capacity_exact(self):
        z={"edges":[{"id":"stay","from":"A","to":"A","segments":[[1,0,1]]}],"start":"A","energy_step_j":1,"capacity_j":0,"reserve_j":0,"charge_w":3,"discharge_w":3,"eta_charge":1,"eta_discharge":1}
        r=solve(z);self.assertEqual((r["lower_mw"],r["upper_mw"],r["grid_states"]),(0,0,1))
    def test_cli_with_checked_controls(self):
        ok=subprocess.run([sys.executable,"-I","orbitbracket.py","EXAMPLE.json"],cwd=ROOT,text=True,capture_output=True)
        self.assertEqual(ok.returncode,0,ok.stderr)
        self.assertEqual(json.loads(ok.stdout)["first_impossible_mw"],3750)
        fail=subprocess.run([sys.executable,"-I","orbitbracket.py","INVALID.json"],cwd=ROOT,text=True,capture_output=True)
        self.assertEqual(fail.returncode,2,fail.stderr)

if __name__=="__main__":unittest.main()
