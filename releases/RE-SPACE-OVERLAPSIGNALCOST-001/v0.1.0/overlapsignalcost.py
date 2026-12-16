"""Exact robust two-stage evidence acquisition with overlapping possible labels."""
from functools import lru_cache
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from causalsignalcost import solve as singleton

def solve(s):
    ps=tuple(s["profiles"]); tests=s["tests"]; menus=s["menus"]; charges=s["prefix_costs"]
    if not (1<=len(ps)<=12 and len(tests)<=8 and 1<=len(menus)<=30):raise ValueError("dimensions out of bounds")
    for t in tests.values():
        if set(t["labels"])!=set(ps):raise ValueError("one label set per profile")
        for labels in t["labels"].values():
            if not isinstance(labels,list) or not 1<=len(labels)<=4 or any(not isinstance(x,str) or not x for x in labels) or len(set(labels))!=len(labels):
                raise ValueError("nonempty distinct possible labels required")
    representative={name:dict(t,labels={p:v[0] for p,v in t["labels"].items()}) for name,t in tests.items()}
    nominal=singleton(dict(s,tests=representative))
    def search(charge):
        @lru_cache(None)
        def go(group,history,remaining):
            valid=[(m["reward"],name) for name,m in menus.items()
                   if all(all(v>=(sum(charges[t][p][k] for t in history) if charge else 0)
                              for k,v in enumerate(m["reserves"][p])) for p in group)]
            best=None
            if valid:
                value,name=max(valid);best={"guarantee":value,"menu":name}
            if len(history)==2:return best
            for name,t in tests.items():
                if name in history or t["cost"]>remaining:continue
                labels=sorted({label for p in group for label in t["labels"][p]})
                children={label:go(tuple(p for p in group if label in t["labels"][p]),
                                   history+(name,),remaining-t["cost"]) for label in labels}
                if any(c is None for c in children.values()):continue
                q=min(c["guarantee"] for c in children.values())
                if best is None or q>best["guarantee"]:
                    best={"guarantee":q,"test":name,"branches":children}
            return best
        return go(ps,(),s["budget"])
    return {"no_observation":nominal["no_observation"],"designated_first_labels_charged":nominal["charged"],
            "all_labels_free":search(False),"all_labels_charged":search(True)}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError("supply JSON path")
        with Path(sys.argv[1]).open("rb") as f: raw=f.read(65537)
        if len(raw)>65536:raise ValueError("input too large")
        print(json.dumps(solve(json.loads(raw)),indent=2,sort_keys=True));return 0
    except (ValueError,KeyError,TypeError,OSError,RecursionError) as e:
        print(f"overlapsignalcost: {e}",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
