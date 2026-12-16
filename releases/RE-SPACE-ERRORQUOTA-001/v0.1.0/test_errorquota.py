from itertools import combinations,product
from pathlib import Path
import copy,json,subprocess,sys,unittest
from errorquota import solve
HERE=Path(__file__).parent
EX=json.loads((HERE/"EXAMPLE.json").read_text())

def oracle(s):
    scenarios=[]
    for p,w in s["words"].items():
        for flips in range(s["errors"]+1):
            for subset in combinations(range(len(w)),flips):
                y="".join(str(1-int(c)) if i in subset else c for i,c in enumerate(w))
                scenarios.append((p,y))
    reports=sorted({y for p,y in scenarios}); candidates=[]
    for outputs in product(s["menus"],repeat=len(reports)):
        menu_for=dict(zip(reports,outputs)); seen=[]
        for p,y in scenarios:
            m=s["menus"][menu_for[y]]
            residue=[a-b for a,b in zip(m["reserves"][p],s["burden"][p])]
            if min(residue)<0:break
            seen.append(m["reward"])
        else:candidates.append(min(seen))
    return max(candidates,default=None)

class Qualification(unittest.TestCase):
    def test_redundancy_receipt(self):
        self.assertEqual([solve(EX[k])["charged_report_guarantee"] for k in
                          ("clean_pair","corrupt_pair","corrupt_triplet","triplet_excess_cost")],[8,0,8,0])
    def test_complete_adversarial_policies(self):
        symbols=["00","01","10","11"]; count=0
        for a,b,t,c1,c2 in product(symbols,symbols,range(2),range(3),range(3)):
            s=copy.deepcopy(EX["clean_pair"]);s["words"]={"a":a,"b":b};s["errors"]=t
            s["burden"]={"a":[c1,0],"b":[c2,0]}
            self.assertEqual(solve(s)["charged_report_guarantee"],oracle(s))
            count+=1
        self.assertEqual(count,288)
    def test_robust_radius_monotonicity(self):
        s=EX["corrupt_triplet"]
        values=[solve(dict(s,errors=t))["charged_report_guarantee"] for t in range(4)]
        self.assertEqual(values,[8,8,0,0])
    def test_infeasible_different_from_zero(self):
        s=copy.deepcopy(EX["corrupt_pair"]);del s["menus"]["mandatory"]
        self.assertIsNone(solve(s)["charged_report_guarantee"])
    def test_actual_cli(self):
        r=subprocess.run([sys.executable,"-B","-I",str(HERE/"errorquota.py"),str(HERE/"EXAMPLE.json")],capture_output=True,check=True)
        self.assertEqual(r.stdout,(HERE/"EXAMPLE-RESULT.json").read_bytes())
