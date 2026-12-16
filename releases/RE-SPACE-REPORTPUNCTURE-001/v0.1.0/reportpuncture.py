"""Optimize a fixed report-coordinate subset under hard prefix reserve and bounded errors."""
from itertools import combinations
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from errorquota import solve as decode

def solve(x):
    words=x["words"];menus=x["menus"];bits=x["coordinates"];t=x["errors"];budget=x["budget"]
    if not 1<=len(bits)<=8 or type(t) is not int or not 0<=t<=len(bits) or type(budget) is not int or budget<0:
        raise ValueError("invalid coordinate count, radius or budget")
    if not words or not menus or any(not isinstance(w,str) or len(w)!=len(bits) or set(w)-{"0","1"} for w in words.values()):
        raise ValueError("invalid codebook")
    k=len(next(iter(next(iter(menus.values()))["reserves"].values())))
    for b in bits:
        if type(b["cost"]) is not int or b["cost"]<=0 or set(b["burden"])!=set(words):
            raise ValueError("invalid coordinate cost or profiles")
        if any(not isinstance(r,list) or len(r)!=k or any(type(z) is not int or z<0 for z in r) for r in b["burden"].values()):
            raise ValueError("invalid coordinate burden")
    zero={p:[0]*k for p in words}
    baseline=decode(dict(words={p:w[0] for p,w in words.items()},menus=menus,burden=zero,errors=0))["no_report"]
    rows=[(0,baseline["reward"],())] if baseline is not None else []
    examined=0
    for size in range(1,len(bits)+1):
        for ix in combinations(range(len(bits)),size):
            cost=sum(bits[i]["cost"] for i in ix)
            if cost>budget:continue
            examined+=1
            r=decode({"words":{p:"".join(w[i] for i in ix) for p,w in words.items()},"menus":menus,
                      "errors":min(t,size),"burden":{p:[sum(bits[i]["burden"][p][j] for i in ix) for j in range(k)] for p in words}})
            reward=r["charged_report_guarantee"]
            if reward is not None:rows.append((cost,reward,ix))
    # Sorted cost, descending reward and deterministic lexicographic witness per cost.
    best=-1;front=[]
    for cost,reward,ix in sorted(rows,key=lambda r:(r[0],-r[1],r[2])):
        if reward>best:
            best=reward
            front.append({"cost":cost,"reward":reward,"coordinates":list(ix)})
    return {"frontier":front,"examined_nonempty":examined}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError("supply one JSON path")
        with Path(sys.argv[1]).open("rb") as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError("input too large")
        print(json.dumps(solve(json.loads(raw)),indent=2,sort_keys=True));return 0
    except (ValueError,KeyError,TypeError,OSError,RecursionError,StopIteration) as e:
        print(f"reportpuncture: {e}",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
