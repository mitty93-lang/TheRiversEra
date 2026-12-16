from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import unittest

from orbitlawset import solve

HERE=Path(__file__).resolve().parent


def full_paths(edges,start,horizon):
    # Enumerate completed routes even after an energy failure, so each path
    # carries its full (rather than absorbing-prefix) probability.
    if not horizon:
        yield ()
    else:
        for i,(a,b,d) in enumerate(edges):
            if a==start:
                for tail in full_paths(edges,b,horizon-1):yield ((i,d),)+tail


def reference(rows,start,horizon,cap,law):
    failure=F(0);total=F(0);n=0
    for path in full_paths(rows,start,horizon):
        amount=cap;p=F(1);failed=False
        for i,d in path:
            p*=F(law[i])
            amount=min(cap,amount-d)
            failed |= amount<0
        total+=p; n+=1
        if failed:failure+=p
    assert total==1
    return failure,n


class LawSetTests(unittest.TestCase):
    def test_exhaustive_complete_weighted_paths(self):
        edges=[[0,0,-1],[0,1,2],[1,0,-2],[1,1,1]]
        probes=tuple(F(p,2) for p in range(3))
        n=0
        for p,q,r,s,h,cap in product(probes,probes,probes,probes,range(5),range(3)):
            laws={"A":list(map(str,(p,1-p,q,1-q))),"B":list(map(str,(r,1-r,s,1-s)))}
            data={"states":2,"start":0,"max_capacity_j":cap,"steps":h,
                  "risk_limit":"1/3","outcomes":edges,"laws":laws}
            result=solve(data)
            for row in result["capacity_results"]:
                outcomes={}
                for key,law in laws.items():
                    risk,count=reference(edges,0,h,row["capacity_j"],law)
                    outcomes[key]=str(risk);n+=count
                self.assertEqual(outcomes,row["risk_by_law"])
                gold=list(map(F,outcomes.values()))
                self.assertEqual(row["fixed_interval"],list(map(str,(min(gold),max(gold)))))
                self.assertEqual(row["low_laws"],[k for k,v in outcomes.items() if F(v)==min(gold)])
                self.assertEqual(row["high_laws"],[k for k,v in outcomes.items() if F(v)==max(gold)])
        self.assertEqual(n,30132)
        print(f"Independent complete weighted paths: {n}")

    def test_strict_relaxation_and_inverted_witness(self):
        example=json.loads((HERE/"EXAMPLE.json").read_text())
        r=solve(example)
        self.assertEqual(r["capacity_results"][0]["fixed_interval"],["0","0"])
        self.assertEqual(r["capacity_results"][0]["rectangular_interval"],["0","1"])
        self.assertEqual((r["fixed_minimum_capacity_j"],r["rectangular_minimum_capacity_j"]),(0,1))
        for row in example["outcomes"][2:6]:row[2]=1-row[2]
        s=solve(example)
        self.assertEqual(s["capacity_results"][0]["fixed_interval"],["1","1"])
        self.assertEqual(s["capacity_results"][0]["rectangular_interval"],["0","1"])

    def test_endpoint_sampling_misses_interior_fixed_law(self):
        # Failure iff the first outcome takes the p branch and the second
        # takes the 1-p branch: stationary failure p*(1-p).
        edges=[[0,1,0],[0,2,0],[1,2,1],[1,2,0],[2,2,0]]
        two={"left":[0,1,1,0,1],"right":[1,0,0,1,1]}
        data={"states":3,"start":0,"max_capacity_j":0,"steps":2,"risk_limit":"1/4",
              "outcomes":edges,"laws":two}
        self.assertEqual(solve(data)["capacity_results"][0]["fixed_interval"],["0","0"])
        two["mid"]=["1/2","1/2","1/2","1/2",1]
        self.assertEqual(solve(data)["capacity_results"][0]["fixed_interval"],["0","1/4"])

    def test_valid_decimal_retry(self):
        spec={"states":1,"start":0,"max_capacity_j":0,"steps":1,"risk_limit":"0.00001",
              "outcomes":[[0,0,0],[0,0,1]],"laws":{"tiny":["0.99999","0.00001"]}}
        r=solve(spec)
        self.assertEqual(r["capacity_results"][0]["rectangular_interval"],["1/100000"]*2)
        self.assertEqual(r["fixed_minimum_capacity_j"],0)

    def test_exact_packaged_cli(self):
        exe=[sys.executable,"-B","-I",str(HERE/"orbitlawset.py")]
        good=subprocess.run(exe+[str(HERE/"EXAMPLE.json")],capture_output=True,check=True)
        self.assertEqual(good.stdout,(HERE/"EXAMPLE-RESULT.json").read_bytes())
        bad=subprocess.run(exe+[str(HERE/"INVALID.json")],capture_output=True)
        self.assertFalse(bad.stdout)
        self.assertEqual(bad.returncode,2)

if __name__=="__main__":
    unittest.main()
