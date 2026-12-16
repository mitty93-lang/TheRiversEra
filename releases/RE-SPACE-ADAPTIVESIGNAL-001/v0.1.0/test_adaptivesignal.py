import copy,itertools,json,unittest
from pathlib import Path
import adaptivesignal

SPEC=json.loads(Path(__file__).with_name("EXAMPLE.json").read_text())

def brute(spec):
    # Enumerate whole policies, not the solver's local maxima. Evaluate directly profile by profile.
    profiles=spec["profiles"]; names=list(spec["tests"]); tests=spec["tests"]; menus=spec["menus"]
    scores=[None,None,None]
    def check(select,level):
        groups={}
        for p in profiles:
            h=select(p)
            groups.setdefault(h,[]).append(p)
        for outputs in itertools.product(menus,repeat=len(groups)):
            policy=dict(zip(groups,outputs))
            records=[(p,menus[policy[h]]) for h,g in groups.items() for p in g]
            if any(any(x<0 for x in m["reserves"][p]) for p,m in records): continue
            q=min(m["reward"] for p,m in records)
            for i in range(level,3):
                if scores[i] is None or q>scores[i]: scores[i]=q
    check(lambda p:(),0)
    for first in names:
        if tests[first]["cost"]>spec["budget"]: continue
        labels=tests[first]["labels"]
        labels_set=sorted(set(labels.values()))
        options=[None]+[t for t in names if t!=first and tests[t]["cost"]+tests[first]["cost"]<=spec["budget"]]
        for second in itertools.product(options,repeat=len(labels_set)):
            branch=dict(zip(labels_set,second))
            def observe(p):
                c=labels[p]; t=branch[c]
                return (c,) if t is None else (c,t,tests[t]["labels"][p])
            check(observe,1 if len(set(second))==1 else 2)
    return scores

def scores(spec):
    return [r["guarantee"] if r is not None else None for r in adaptivesignal.solve(spec).values()]

class Qualification(unittest.TestCase):
    def test_golden(self):
        self.assertEqual(scores(SPEC),[0,0,9])
        self.assertEqual(brute(SPEC),[0,0,9])
    def test_independent_games(self):
        for left,right in itertools.product(range(16),repeat=2):
            toy=copy.deepcopy(SPEC)
            for t,bits in (("left",left),("right",right)):
                toy["tests"][t]["labels"]={p:str((bits>>i)&1) for i,p in enumerate(toy["profiles"])}
            for budget in range(3):
                toy["budget"]=budget
                self.assertEqual(scores(toy),brute(toy))
    def test_missing_safe_fallback(self):
        toy=copy.deepcopy(SPEC); del toy["menus"]["mandatory"]
        self.assertEqual(scores(toy),[None,None,9])
    def test_deadline_not_repaired_at_end(self):
        toy=copy.deepcopy(SPEC); toy["budget"]=0
        toy["menus"]["a0"]["reserves"]={p:[-1,10] for p in toy["profiles"]}
        self.assertEqual(scores(toy),[0,0,0])
    def test_nonpositive_cost(self):
        toy=copy.deepcopy(SPEC); toy["tests"]["left"]["cost"]=0
        with self.assertRaises(ValueError): adaptivesignal.solve(toy)
