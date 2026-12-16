from itertools import product
from pathlib import Path
import copy,json,subprocess,sys,unittest
from reportpuncture import solve
HERE=Path(__file__).parent
EX=json.loads((HERE/"EXAMPLE.json").read_text())

def direct(x,available):
    n=len(x["coordinates"]);overall=None
    for mask in range(1<<n):
        keep=[i for i in range(n) if mask&(1<<i)]
        cost=sum(x["coordinates"][i]["cost"] for i in keep)
        if cost>available:continue
        scores=[]
        for y in product("01",repeat=len(keep)):
            compatible=[p for p,w in x["words"].items() if sum(a!=w[i] for i,a in zip(keep,y))<=x["errors"]]
            if not compatible:continue
            gains=[]
            for menu in x["menus"].values():
                slack={p:menu["reserves"][p][:] for p in compatible}
                for i in keep:
                    for p in compatible:slack[p]=[u-v for u,v in zip(slack[p],x["coordinates"][i]["burden"][p])]
                if min(z for w in slack.values() for z in w)>=0:gains.append(menu["reward"])
            if not gains:break
            scores.append(max(gains))
        else:
            q=min(scores)
            overall=q if overall is None else max(overall,q)
    return overall

class Qualification(unittest.TestCase):
    def test_unique_affordable_redundancy(self):
        r=solve(EX)
        self.assertEqual(r["frontier"],[{"cost":0,"reward":0,"coordinates":[]},{"cost":5,"reward":8,"coordinates":[1,2,3]}])
    def test_all_case_budget_frontiers(self):
        count=0
        for code,charge,errors in product(range(16),range(5),range(2)):
            x=copy.deepcopy(EX);x["words"]["b"]=format(code,"04b"); x["errors"]=errors
            for i,b in enumerate(x["coordinates"]):b["burden"]["b"]=[int(i==charge),0]
            r=solve(x)["frontier"]
            for budget in range(7):
                expected=direct(x,budget)
                items=[p["reward"] for p in r if p["cost"]<=budget]
                self.assertEqual(max(items,default=None),expected)
                count+=1
        self.assertEqual(count,1120)
    def test_excess_cost_reduces_gain(self):
        x=copy.deepcopy(EX);x["coordinates"][3]["burden"]["a"]=[2,0]
        self.assertEqual(solve(x)["frontier"],[{"cost":0,"reward":0,"coordinates":[]}])
    def test_invalid_coordinate(self):
        x=copy.deepcopy(EX);x["coordinates"][1]["cost"]=0
        with self.assertRaises(ValueError):solve(x)
    def test_actual_isolated_cli(self):
        p=subprocess.run([sys.executable,"-B","-I",str(HERE/"reportpuncture.py"),str(HERE/"EXAMPLE.json")],capture_output=True,check=True)
        self.assertEqual(p.stdout,(HERE/"EXAMPLE-RESULT.json").read_bytes())
