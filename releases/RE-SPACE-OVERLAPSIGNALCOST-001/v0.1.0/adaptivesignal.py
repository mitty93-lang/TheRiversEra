"""Exact finite two-stage observation games with signed prefix reserves."""
import argparse
import itertools
import json
from pathlib import Path

def solve(spec):
    budget=spec["budget"]
    profiles=spec["profiles"]
    tests=spec["tests"]
    menus=spec["menus"]
    if type(budget) is not int or budget<0 or not profiles or not menus:
        raise ValueError("nonempty profiles and menus; nonnegative integer budget")
    if len(set(profiles))!=len(profiles) or len(set(tests))!=len(tests):
        raise ValueError("duplicate profiles or tests")
    horizons=set()
    for t in tests.values():
        if type(t["cost"]) is not int or t["cost"]<=0 or set(t["labels"])!=set(profiles):
            raise ValueError("tests require positive costs and one label per profile")
        if any(not isinstance(v,str) for v in t["labels"].values()):
            raise ValueError("labels must be strings")
    for menu in menus.values():
        if type(menu["reward"]) is not int or menu["reward"]<0 or set(menu["reserves"])!=set(profiles):
            raise ValueError("menus require nonnegative rewards and one reserve trace per profile")
        for trace in menu["reserves"].values():
            if not isinstance(trace,list) or not trace or any(type(x) is not int for x in trace):
                raise ValueError("trace must list signed integer prefix reserves")
            horizons.add(len(trace))
    if len(horizons)!=1: raise ValueError("all traces need the same checkpoints")
    def split(group, test):
        out={}
        for profile in group:
            out.setdefault(tests[test]["labels"][profile],[]).append(profile)
        return out
    def leaf(group):
        candidates=[(v["reward"],k) for k,v in menus.items()
                    if all(min(v["reserves"][p])>=0 for p in group)]
        if not candidates: return None
        reward,menu=max(candidates)
        return {"guarantee":reward,"menu":menu}
    def node(test, children):
        if any(v is None for v in children.values()): return None
        return {"guarantee":min(v["guarantee"] for v in children.values()),"test":test,"branches":children}
    def best(candidates):
        return max((c for c in candidates if c is not None),key=lambda c:c["guarantee"],default=None)
    subsets=[s for n in (1,2) for s in itertools.combinations(tests,n)
             if sum(tests[t]["cost"] for t in s)<=budget]
    def fixed(group, seq):
        if not seq: return leaf(group)
        return node(seq[0],{k:fixed(g,seq[1:]) for k,g in split(group,seq[0]).items()})
    baseline=leaf(profiles)
    fixed_best=best([baseline]+[fixed(profiles,s) for s in subsets])
    adaptive=[baseline]
    for t in tests:
        remaining=budget-tests[t]["cost"]
        if remaining<0: continue
        adaptive.append(node(t,{k:best([leaf(g)]+[fixed(g,(u,)) for u in tests if u!=t and tests[u]["cost"]<=remaining])
                                for k,g in split(profiles,t).items()}))
    return {"no_signal":baseline,"fixed":fixed_best,"adaptive":best(adaptive)}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec",type=Path)
    args=parser.parse_args()
    print(json.dumps(solve(json.loads(args.spec.read_text(encoding="utf-8"))),sort_keys=True,indent=2))
if __name__=="__main__": main()
