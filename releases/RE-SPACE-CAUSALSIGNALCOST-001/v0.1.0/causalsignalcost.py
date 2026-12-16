"""Price contingent observations against the same hard prefix reserves as the selected menu."""
from functools import lru_cache
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from adaptivesignal import solve as free

def solve(spec):
    reference=free(spec)
    tests=spec["tests"]; menus=spec["menus"]; profiles=tuple(spec["profiles"])
    demand=spec["prefix_costs"]
    if set(demand)!=set(tests): raise ValueError("missing or extra test cost table")
    k=len(next(iter(next(iter(menus.values()))["reserves"].values())))
    for name in tests:
        for rows in [demand[name]]:
            if set(rows)!=set(profiles): raise ValueError("provide costs for every profile")
            for trace in rows.values():
                if not isinstance(trace,list) or len(trace)!=k or any(type(x) is not int or x<0 for x in trace):
                    raise ValueError("cost traces must be nonnegative integer vectors")

    @lru_cache(None)
    def visit(group, path, remaining):
        by_menu=[]
        for name,menu in menus.items():
            if all(all(margin>=sum(demand[t][p][i] for t in path)
                       for i,margin in enumerate(menu["reserves"][p])) for p in group):
                by_menu.append((menu["reward"],name))
        candidates=[]
        if by_menu:
            reward,name=max(by_menu)
            candidates.append({"guarantee":reward,"menu":name})
        if len(path)<2:
            for test,desc in tests.items():
                if test in path or desc["cost"]>remaining: continue
                branches={}
                for p in group: branches.setdefault(desc["labels"][p],[]).append(p)
                children={label:visit(tuple(branch),path+(test,),remaining-desc["cost"])
                          for label,branch in branches.items()}
                if all(a is not None for a in children.values()):
                    candidates.append({"guarantee":min(a["guarantee"] for a in children.values()),
                                       "test":test,"branches":children})
        return max(candidates,key=lambda q:q["guarantee"],default=None)
    return {"no_observation":reference["no_signal"],"free_reserve_accounting":reference["adaptive"],
            "charged":visit(profiles,(),spec["budget"])}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError("supply JSON path")
        with Path(sys.argv[1]).open("rb") as f: raw=f.read(65537)
        if len(raw)>65536: raise ValueError("input too large")
        print(json.dumps(solve(json.loads(raw)),indent=2,sort_keys=True))
        return 0
    except (ValueError,KeyError,TypeError,OSError,RecursionError) as e:
        print(f"causalsignalcost: {e}",file=sys.stderr); return 2
if __name__=="__main__":raise SystemExit(main())
