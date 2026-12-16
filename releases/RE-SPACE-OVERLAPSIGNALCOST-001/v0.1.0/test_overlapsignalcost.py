from pathlib import Path
from itertools import product
import copy,json,subprocess,sys,unittest
from overlapsignalcost import solve
HERE=Path(__file__).parent
EX=json.loads((HERE/"EXAMPLE.json").read_text())

def oracle(s,charge):
    ps=s["profiles"]; tests=s["tests"]; menus=s["menus"]; costs=s["prefix_costs"]
    def admissible(ts):return sum(tests[t]["cost"] for t in ts)<=s["budget"]
    best=None
    for root in [None]+[t for t in tests if admissible([t])]:
        branches=sorted({i for p in ps for i in tests[root]["labels"][p]}) if root else [""]
        seconds=[None]+[t for t in tests if root and t!=root and admissible([root,t])]
        for actions in product(seconds,repeat=len(branches)):
            choice=dict(zip(branches,actions)); traces=[]
            for p in ps:
                one=tests[root]["labels"][p] if root else [""]
                for first in one:
                    t=choice[first]
                    for second in tests[t]["labels"][p] if t else [""]:
                        traces.append((p,(first,second),[o for o in (root,t) if o]))
            histories=sorted({h for _,h,_ in traces})
            for guesses in product(menus,repeat=len(histories)):
                lookup=dict(zip(histories,guesses)); score=[]
                for p,h,ts in traces:
                    m=menus[lookup[h]]
                    burden=list(map(sum,zip(*(costs[t][p] for t in ts)))) if ts and charge else [0]*len(m["reserves"][p])
                    if any(b>a for a,b in zip(m["reserves"][p],burden)):break
                    score.append(m["reward"])
                else:
                    q=min(score)
                    best=q if best is None else max(best,q)
    return best

def v(row,key):return None if row[key] is None else row[key]["guarantee"]

class Qualification(unittest.TestCase):
    def test_overlap_reduces_guarantee(self):
        r=solve(EX)
        self.assertEqual([v(r,k) for k in ("no_observation","designated_first_labels_charged","all_labels_free","all_labels_charged")],[0,9,0,0])
    def test_independent_ambiguity_and_charges(self):
        for budget,amb,cost in product(range(3),range(16),range(4)):
            s=copy.deepcopy(EX);s["budget"]=budget
            for i,p in enumerate(s["profiles"]):
                k=s["tests"]["group"]["labels"][p][0]
                s["tests"]["group"]["labels"][p]=[k]+([{"a":"b","b":"a"}[k]] if amb&(1<<i) else [])
                s["prefix_costs"]["left"][p]=[int(i==cost),0]
            r=solve(s)
            self.assertEqual(v(r,"all_labels_free"),oracle(s,False))
            self.assertEqual(v(r,"all_labels_charged"),oracle(s,True))
            self.assertLessEqual(v(r,"all_labels_charged"),v(r,"designated_first_labels_charged"))
    def test_singleton_preserves_every_nominal_branch(self):
        s=copy.deepcopy(EX)
        for t in s["tests"].values(): t["labels"]={p:xs[:1] for p,xs in t["labels"].items()}
        r=solve(s)
        self.assertEqual(v(r,"all_labels_charged"),9)
        self.assertEqual(v(r,"all_labels_charged"),v(r,"designated_first_labels_charged"))
    def test_invalid_empty_labels(self):
        s=copy.deepcopy(EX);s["tests"]["group"]["labels"]["b0"]=[]
        with self.assertRaises(ValueError):solve(s)
    def test_actual_isolated_cli(self):
        r=subprocess.run([sys.executable,"-B","-I",str(HERE/"overlapsignalcost.py"),str(HERE/"EXAMPLE.json")],capture_output=True,check=True)
        self.assertEqual(r.stdout,(HERE/"EXAMPLE-RESULT.json").read_bytes())
