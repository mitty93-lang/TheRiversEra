"""Exact feasible optional reward with a bounded binary reporting error."""
from itertools import product
from pathlib import Path
import json,sys

def solve(s):
    words=s["words"]; menus=s["menus"]; burdens=s["burden"]; errors=s["errors"]
    if not 1<=len(words)<=16 or not 1<=len(menus)<=48 or set(burdens)!=set(words):
        raise ValueError("invalid profile, burden or menu count")
    length=len(next(iter(words.values())))
    if not 1<=length<=12 or type(errors) is not int or not 0<=errors<=length:
        raise ValueError("invalid word length or error radius")
    if any(not isinstance(w,str) or len(w)!=length or set(w)-{"0","1"} for w in words.values()):
        raise ValueError("words must be bounded equal-length binary strings")
    k=len(next(iter(burdens.values())))
    if not 1<=k<=16 or any(not isinstance(v,list) or len(v)!=k or any(type(z) is not int or z<0 for z in v) for v in burdens.values()):
        raise ValueError("invalid burden")
    for m in menus.values():
        if type(m["reward"]) is not int or m["reward"]<0 or set(m["reserves"])!=set(words):
            raise ValueError("invalid menu")
        if any(not isinstance(v,list) or len(v)!=k or any(type(z) is not int for z in v) for v in m["reserves"].values()):
            raise ValueError("invalid reserve")
    def leaf(ps,charge):
        fits=[(m["reward"],name) for name,m in menus.items() if
              all(all(r >= (b if charge else 0) for r,b in zip(m["reserves"][p],burdens[p])) for p in ps)]
        if not fits:return None
        score,name=max(fits)
        return {"reward":score,"menu":name}
    branches={}
    for ys in product("01",repeat=length):
        y="".join(ys)
        ps=sorted(p for p,w in words.items() if sum(a!=b for a,b in zip(w,y))<=errors)
        if ps:branches[y]={"possible_profiles":ps,"decision":leaf(ps,True)}
    baseline=leaf(words,False)
    return {"no_report":baseline,"charged_report_policy":branches,
            "charged_report_guarantee": None if any(v["decision"] is None for v in branches.values())
             else min(v["decision"]["reward"] for v in branches.values())}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError("supply JSON path")
        with Path(sys.argv[1]).open("rb") as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError("input too large")
        cases=json.loads(raw)
        if not isinstance(cases,dict) or not 1<=len(cases)<=8:raise ValueError("supply 1-8 named cases")
        print(json.dumps({k:solve(v) for k,v in cases.items()},indent=2,sort_keys=True));return 0
    except (ValueError,KeyError,TypeError,OSError,RecursionError) as e:
        print(f"errorquota: {e}",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
