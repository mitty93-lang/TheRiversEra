from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json
import subprocess
import sys
import unittest

from orbitswitchrisk import solve

HERE=Path(__file__).resolve().parent


def oracle(inp):
    """Enumerate complete transition histories, even after failure."""
    rows=inp["transitions"]
    horizon=inp["horizon"]
    cap=inp["capacity_j"]
    indexed=[[i for i in range(len(rows)) if rows[i][0]==s] for s in range(inp["states"])]
    first=[F(0)]*horizon
    loss=F(0)
    terminal=defaultdict(F)
    visited=0
    for choices in product(range(2),repeat=horizon):
        state=inp["start"]
        energy=cap
        mass=F(1)
        fail=None
        for k,choice in enumerate(choices):
            a,state,p,draw=rows[indexed[state][choice]]
            mass *= F(p)
            if fail is None:
                if draw>energy:
                    fail=(k,draw-energy)
                else:
                    energy=min(energy-draw,cap)
        visited+=1
        if not mass:
            continue
        if fail is None:
            terminal[state,energy]+=mass
        else:
            k,j=fail
            first[k]+=mass
            loss+=mass*j
    risk=sum(first,F(0))
    return {"first_shortfall_probability_by_step":[str(x) for x in first],
            "shortfall_probability":str(risk),
            "survival_probability":str(1-risk),
            "expected_first_unserved_j":str(loss),
            "conditional_first_unserved_j":str(loss/risk) if risk else None,
            "survivor_terminal_distribution":[[v,e,str(p)] for (v,e),p in sorted(terminal.items())]},visited


class RiskTests(unittest.TestCase):
    def test_exact_histories(self):
        count=0
        for a,b,cap,horizon,start in product((F(0),F(1,2),F(1)),(F(1,3),F(2,3),F(1)),range(4),range(7),range(2)):
            case={"states":2,"start":start,"capacity_j":cap,"horizon":horizon,
                  "transitions":[[0,0,str(a),-1],[0,1,str(1-a),2],
                                 [1,0,str(b),-2],[1,1,str(1-b),1]]}
            exp,n=oracle(case)
            self.assertEqual(solve(case),exp)
            count+=n
        self.assertEqual(count,9144)
        print(f"Independent complete weighted histories: {count}")

    def test_known_result(self):
        r=solve(json.loads((HERE/"EXAMPLE.json").read_text()))
        self.assertEqual(r["first_shortfall_probability_by_step"],["0","1/3","1/6"])
        self.assertEqual(r["shortfall_probability"],"1/2")
        self.assertEqual(r["expected_first_unserved_j"],"1/2")
        self.assertEqual(r["survivor_terminal_distribution"],[[0,3,"7/24"],[1,1,"5/24"]])

    def test_maximum_bounds_and_larger_loss(self):
        case={"states":1,"start":0,"capacity_j":128,"horizon":32,
              "transitions":[[0,0,"1/2",128],[0,0,"1/2",-128]]}
        r=solve(case)
        self.assertEqual(F(r["expected_first_unserved_j"]),128*F(r["shortfall_probability"]))
        self.assertEqual(F(r["shortfall_probability"])+F(r["survival_probability"]),1)

    def test_extracted_cli(self):
        exe=[sys.executable,"-B","-I",str(HERE/"orbitswitchrisk.py")]
        raw=subprocess.run(exe+[str(HERE/"EXAMPLE.json")],capture_output=True, check=True)
        self.assertEqual(raw.stdout,(HERE/"EXAMPLE-RESULT.json").read_bytes())
        bad=subprocess.run(exe+[str(HERE/"INVALID.json")],capture_output=True)
        self.assertFalse(bad.stdout)
        self.assertEqual(bad.returncode,2)

if __name__=="__main__":
    unittest.main()
