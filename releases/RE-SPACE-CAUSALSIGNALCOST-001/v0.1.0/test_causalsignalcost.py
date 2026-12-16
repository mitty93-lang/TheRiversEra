import copy,itertools,json,subprocess,sys,unittest
from pathlib import Path
import causalsignalcost
HERE=Path(__file__).parent
EX=json.loads((HERE/"EXAMPLE.json").read_text())

def whole_policy(s,charge):
    ps=s["profiles"]; tests=s["tests"]; menus=s["menus"]
    values=[]
    roots=[None]+[t for t in tests if tests[t]["cost"]<=s["budget"]]
    for root in roots:
        labels={p:tests[root]["labels"][p] if root else "" for p in ps}
        outcomes=list(set(labels.values()))
        second=[None]+[t for t in tests if root and t!=root and tests[root]["cost"]+tests[t]["cost"]<=s["budget"]]
        for choices in itertools.product(second,repeat=len(outcomes)):
            by_lab=dict(zip(outcomes,choices))
            def history(p):
                lab=labels[p]; t=by_lab[lab]
                return lab,t,tests[t]["labels"][p] if t else ""
            visited=set(map(history,ps))
            for assignment in itertools.product(menus,repeat=len(visited)):
                plan=dict(zip(visited,assignment)); rewards=[]
                for p in ps:
                    h=history(p); kept=menus[plan[h]]
                    v=list(kept["reserves"][p])
                    if charge:
                        for name in (root,h[1]):
                            if name:v=[x-y for x,y in zip(v,s["prefix_costs"][name][p])]
                    if min(v)<0:break
                    rewards.append(kept["reward"])
                if len(rewards)==len(ps):values.append(min(rewards))
    return max(values,default=None)

def value(r,k):return None if r[k] is None else r[k]["guarantee"]

class Qualification(unittest.TestCase):
    def test_free_gain_removed_by_charge(self):
        r=causalsignalcost.solve(EX)
        keys=("no_observation","free_reserve_accounting","charged")
        self.assertEqual([value(r,k) for k in keys],[0,9,0])
    def test_independent_games_and_monotone_debit(self):
        for b,left,right in itertools.product(range(3),range(16),range(16)):
            s=copy.deepcopy(EX);s["budget"]=b
            for name,mask in (("left",left),("right",right)):
                for i,p in enumerate(s["profiles"]):
                    s["prefix_costs"][name][p]=[(mask>>i)&1,0]
            r=causalsignalcost.solve(s)
            self.assertEqual(value(r,"charged"),whole_policy(s,True))
            self.assertEqual(value(r,"free_reserve_accounting"),whole_policy(s,False))
            self.assertLessEqual(value(r,"charged"),value(r,"free_reserve_accounting"))
    def test_zero_cost_agrees_and_surplus_later_is_not_repair(self):
        s=copy.deepcopy(EX)
        for v in s["prefix_costs"].values():
            for p in v:v[p]=[0,0]
        self.assertEqual(value(causalsignalcost.solve(s),"charged"),9)
        s["prefix_costs"]["left"]["a0"]=[1,0]
        self.assertEqual(value(causalsignalcost.solve(s),"charged"),0)
    def test_negative_cost_rejected(self):
        s=copy.deepcopy(EX);s["prefix_costs"]["left"]["a0"]=[-1,0]
        with self.assertRaises(ValueError):causalsignalcost.solve(s)
    def test_extracted_cli(self):
        run=subprocess.run([sys.executable,"-B","-I",str(HERE/"causalsignalcost.py"),str(HERE/"EXAMPLE.json")],capture_output=True,check=True)
        self.assertEqual(run.stdout,(HERE/"EXAMPLE-RESULT.json").read_bytes())
