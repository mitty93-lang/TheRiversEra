from itertools import product
from pathlib import Path
import copy,json,subprocess,sys,unittest
from tracesignalcost import solve
HERE=Path(__file__).parent
EX=json.loads((HERE/"EXAMPLE.json").read_text())

def oracle(s,relax=False):
    names=list(s["tests"]); worlds=[]
    for p in s["profiles"]:
        raw=s["traces"][p]
        rs=product(*(set(r[j] for r in raw) for j in range(len(names)))) if relax else raw
        worlds.extend((p,d) for d in rs)
    out=[]
    cost=lambda seq:sum(s["tests"][names[j]]["cost"] for j in seq)
    for j in [None]+[x for x in range(len(names)) if cost([x])<=s["budget"]]:
        labels=sorted({r[j] for p,r in worlds}) if j is not None else [""]
        tails=[None]+[t for t in range(len(names)) if j is not None and j!=t and cost([j,t])<=s["budget"]]
        for route in product(tails,repeat=len(labels)):
            actions=dict(zip(labels,route)); histories={}
            for p,r in worlds:
                label=r[j] if j is not None else ""
                t=actions[label]
                seq=tuple(x for x in (j,t) if x is not None)
                h=(label,r[t] if t is not None else "")
                histories.setdefault(h,[]).append((p,seq))
            for selections in product(s["menus"],repeat=len(histories)):
                scores=[]
                for m,reqs in zip(selections,histories.values()):
                    menu=s["menus"][m]
                    for p,seq in reqs:
                        reserve=list(menu["reserves"][p])
                        for t in seq:
                            reserve=[a-b for a,b in zip(reserve,s["tests"][names[t]]["burden"][p])]
                        if min(reserve)<0:break
                    else:
                        scores.append(menu["reward"]);continue
                    break
                else:out.append(min(scores))
    return max(out,default=None)

def value(r,k):return None if r[k] is None else r[k]["guarantee"]

class Qualification(unittest.TestCase):
    def test_exact_correlation_witness(self):
        r=solve(EX)
        self.assertEqual([value(r,k) for k in ("no_observation","declared","cartesian")],[0,8,0])
        self.assertEqual(r["world_counts"],{"declared":4,"cartesian":8})
    def test_optimizers_agree_with_independent_complete_policies(self):
        outcomes=list(product("01",repeat=2)); count=0
        for ia,ib,b in product(range(1,16),range(1,16),range(3)):
            s=copy.deepcopy(EX);s["budget"]=b
            s["traces"]={p:[list(v) for j,v in enumerate(outcomes) if mask&(1<<j)]
                         for p,mask in (("a",ia),("b",ib))}
            r=solve(s)
            self.assertEqual(value(r,"declared"),oracle(s))
            self.assertEqual(value(r,"cartesian"),oracle(s,True))
            self.assertLessEqual(value(r,"cartesian"),value(r,"declared"))
            count+=1
        self.assertEqual(count,675)
    def test_cost_can_erase_correlation_value(self):
        s=copy.deepcopy(EX);s["tests"]["late"]["burden"]["b"]=[2,0]
        self.assertEqual(value(solve(s),"declared"),0)
    def test_invalid_empty_trace(self):
        s=copy.deepcopy(EX);s["traces"]["a"]=[]
        with self.assertRaises(ValueError):solve(s)
    def test_isolated_cli(self):
        r=subprocess.run([sys.executable,"-B","-I",str(HERE/"tracesignalcost.py"),str(HERE/"EXAMPLE.json")],capture_output=True,check=True)
        self.assertEqual(r.stdout,(HERE/"EXAMPLE-RESULT.json").read_bytes())
