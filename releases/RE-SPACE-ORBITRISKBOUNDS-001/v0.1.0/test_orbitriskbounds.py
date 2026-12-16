from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json
import subprocess
import sys
import unittest

from orbitriskbounds import solve

HERE=Path(__file__).resolve().parent


def explicit_risk(decision, cap, steps, draws):
    """Sum all fully enumerated histories, selecting declared policy rows."""
    result=F(0)
    for history in product(range(len(draws)),repeat=steps):
        energy=cap
        weight=F(1)
        for t,edge in enumerate(history):
            weight*=decision[t,energy][edge]
            energy-=draws[edge]
            if energy<0:
                # The tail beyond failure represents unresolved histories.
                result += weight / (len(draws)**(steps-t-1))
                break
            energy=min(cap,energy)
    return result


class BoundsTests(unittest.TestCase):
    def test_independent_complete_state_time_policies(self):
        policies=0
        for bounds in product(((0,2),(1,3)),repeat=3):
            vertices=[]
            # Every vertex of the rational box intersected with sum(p)=1
            # lies on the quarter grid here; enumerate the whole grid anyway.
            for p in product(range(5),repeat=3):
                if sum(p)==4 and all(a<=x<=b for x,(a,b) in zip(p,bounds)):
                    vertices.append(tuple(F(x,4) for x in p))
            for draws in ((-1,0,1),(-1,1,2),(0,1,2)):
                rows=[[0,0,str(F(a,4)),str(F(b,4)),d] for (a,b),d in zip(bounds,draws)]
                for steps in range(3):
                    result=solve({"states":1,"start":0,"max_capacity_j":1,"steps":steps,
                                  "risk_limit":"1/2","transitions":rows})
                    for cap,low,high in result["bounds_by_capacity"]:
                        # Enumerate all allowed policy choices at every potentially
                        # reachable decision point in the *full* finite tree.
                        reachable=({cap},set(min(cap,cap-d) for d in draws if d<=cap))
                        contexts=[(t,e) for t in range(steps) for e in sorted(reachable[t])]
                        risks=[explicit_risk(dict(zip(contexts,v)),cap,steps,draws)
                               for v in product(vertices,repeat=len(contexts))]
                        self.assertEqual((F(low),F(high)),(min(risks),max(risks)))
                        policies+=len(risks)
        print(f"Independent complete quarter-grid policies: {policies}")
        self.assertEqual(policies,6996)

    def test_two_profile_point_reduction(self):
        rows=[[0,0,"1/2","1/2",-2],[0,1,"1/2","1/2",2],
              [1,0,"1/3","1/3",-2],[1,1,"2/3","2/3",2]]
        result=solve({"states":2,"start":0,"max_capacity_j":3,"steps":3,
                      "risk_limit":"1/2","transitions":rows})
        self.assertEqual(result["bounds_by_capacity"][-1],[3,"1/2","1/2"])
        self.assertTrue(all(lo==hi for _,lo,hi in result["bounds_by_capacity"]))

    def test_exact_threshold_and_impossible(self):
        fixture=json.loads((HERE/"EXAMPLE.json").read_text())
        out=solve(fixture)
        self.assertEqual(out["bounds_by_capacity"],[[0,"7/16","15/16"],[1,"1/16","9/16"],[2,"0","0"]])
        self.assertEqual(out["minimum_robust_capacity_j"],2)
        fixture.update(max_capacity_j=1)
        self.assertIsNone(solve(fixture)["minimum_robust_capacity_j"])
        fixture.update(risk_limit="9/16")
        self.assertEqual(solve(fixture)["minimum_robust_capacity_j"],1)

    def test_extracted_cli(self):
        exe=[sys.executable,"-B","-I",str(HERE/"orbitriskbounds.py")]
        good=subprocess.run(exe+[str(HERE/"EXAMPLE.json")],capture_output=True,check=True)
        self.assertEqual(good.stdout,(HERE/"EXAMPLE-RESULT.json").read_bytes())
        bad=subprocess.run(exe+[str(HERE/"INVALID.json")],capture_output=True)
        self.assertEqual(bad.returncode,2)
        self.assertFalse(bad.stdout)


if __name__=="__main__":
    unittest.main()
