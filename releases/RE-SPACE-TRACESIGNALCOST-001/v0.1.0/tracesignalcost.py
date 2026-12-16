"""Compare declared full observation traces with their coordinatewise product relaxation."""
from functools import lru_cache
from itertools import product
from pathlib import Path
import json,sys

def validate(s):
    ps=s["profiles"]; tests=s["tests"]; menus=s["menus"]
    if not 1<=len(ps)<=8 or len(set(ps))!=len(ps):raise ValueError("provide 1-8 distinct profiles")
    if not 1<=len(tests)<=4 or not 1<=len(menus)<=24:raise ValueError("bad test or menu count")
    def nat(n):return type(n) is int and n>=0
    if not nat(s["budget"]) or any(not nat(t["cost"]) or not t["cost"] for t in tests.values()):
        raise ValueError("bad budget or cost")
    traces=s["traces"]
    if set(traces)!=set(ps):raise ValueError("provide traces for all profiles")
    n=len(tests)
    for rs in traces.values():
        if not 1<=len(rs)<=32 or any(len(r)!=n or not isinstance(r,list) or any(not isinstance(x,str) or not x for x in r) for r in rs):
            raise ValueError("invalid complete label trace")
        if any(len(set(r[i] for r in rs))>4 for i in range(n)):raise ValueError("at most four labels per coordinate")
    sizes=set()
    for m in menus.values():
        if not nat(m["reward"]) or set(m["reserves"])!=set(ps):raise ValueError("bad menu")
        for r in m["reserves"].values():
            if not isinstance(r,list) or not r or any(type(x) is not int for x in r):raise ValueError("bad reserve trace")
            sizes.add(len(r))
    if len(sizes)!=1:raise ValueError("mismatched reserve checkpoints")
    k=sizes.pop()
    for t in tests.values():
        if set(t["burden"])!=set(ps) or any(len(r)!=k or any(not nat(x) for x in r) for r in t["burden"].values()):
            raise ValueError("bad burden")

def solve(s):
    validate(s)
    tests=s["tests"]; names=tuple(tests); menus=s["menus"]
    declared={p:sorted({tuple(r) for r in s["traces"][p]}) for p in s["profiles"]}
    relaxed={p:list(product(*(sorted(set(r[i] for r in rs)) for i in range(len(names)))))
             for p,rs in declared.items()}
    def run(traces,budget):
        worlds=tuple((p,r) for p,rs in traces.items() for r in rs)
        @lru_cache(None)
        def dp(ids,paid,left):
            profiles={worlds[i][0] for i in ids}
            feasible=[(m["reward"],name) for name,m in menus.items()
                      if all(all(v>=sum(tests[names[t]]["burden"][p][k] for t in paid)
                         for k,v in enumerate(m["reserves"][p])) for p in profiles)]
            ans=None
            if feasible:
                q,m=max(feasible);ans={"guarantee":q,"menu":m}
            if len(paid)==2:return ans
            for j,t in enumerate(names):
                cost=tests[t]["cost"]
                if cost>left or j in paid:continue
                groups={}
                for i in ids:groups.setdefault(worlds[i][1][j],[]).append(i)
                children={k:dp(tuple(ids),paid+(j,),left-cost) for k,ids in groups.items()}
                if any(v is None for v in children.values()):continue
                score=min(v["guarantee"] for v in children.values())
                if ans is None or score>ans["guarantee"]:
                    ans={"guarantee":score,"test":t,"branches":children}
            return ans
        return dp(tuple(range(len(worlds))),(),budget)
    return {"no_observation":run(declared,0),"declared":run(declared,s["budget"]),
            "cartesian":run(relaxed,s["budget"]),
            "world_counts":{"declared":sum(map(len,declared.values())),"cartesian":sum(map(len,relaxed.values()))}}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError("supply one JSON path")
        with Path(sys.argv[1]).open("rb") as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError("input too large")
        print(json.dumps(solve(json.loads(raw)),indent=2,sort_keys=True));return 0
    except (ValueError,TypeError,KeyError,OSError,RecursionError) as e:
        print(f"tracesignalcost: {e}",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
