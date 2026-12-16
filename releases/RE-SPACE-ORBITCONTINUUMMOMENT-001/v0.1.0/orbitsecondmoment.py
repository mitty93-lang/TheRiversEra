"""Sharp finite fixed-law expectation with known first and second raw moments."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cubicorbit import q
from orbitmomentlaw import solve as mean_only

def solve(s):
    ref=mean_only({k:s[k] for k in ("model","support","mean")})
    m,v=q(s["mean"]),q(s["second_moment"])
    if not m*m<=v<=m:raise ValueError("moments not possible on unit interval")
    risk={F(x):F(y) for x,y in ref["support_risks"].items()}
    support=tuple(sorted(risk))
    candidates=[]
    for k in (1,2,3):
        for points in combinations(support,k):
            if k==1:
                weights=(F(1),)
            elif k==2:
                x,y=points
                w=(y-m)/(y-x);weights=(w,1-w)
            else:
                weights=[]
                for x in points:
                    y,z=[r for r in points if r!=x]
                    weights.append((v-(y+z)*m+y*z)/((x-y)*(x-z)))
            if min(weights)<0:continue
            if sum(weights)!=1 or sum(x*w for x,w in zip(points,weights))!=m or sum(x*x*w for x,w in zip(points,weights))!=v:
                continue
            law=tuple((x,w) for x,w in zip(points,weights) if w)
            candidates.append((sum(risk[x]*w for x,w in law),law))
    if not candidates:raise ValueError("moments inconsistent with finite support")
    def encode(rows):
        r,w=rows
        return {"risk":str(r),"weights":[[str(x),str(a)] for x,a in w]}
    return {"mean":str(m),"second_moment":str(v),"variance":str(v-m*m),
            "minimum":encode(min(candidates)),"maximum":encode(max(candidates)),
            "mean_only_enclosure":[ref[k]["expected_risk"] for k in ("minimum","maximum")]}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError("supply JSON path")
        with Path(sys.argv[1]).open("rb") as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError("input too large")
        print(json.dumps(solve(json.loads(raw)),indent=2,sort_keys=True));return 0
    except (ValueError,KeyError,TypeError,OSError,RecursionError) as e:
        print(f"orbitsecondmoment: {e}",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
