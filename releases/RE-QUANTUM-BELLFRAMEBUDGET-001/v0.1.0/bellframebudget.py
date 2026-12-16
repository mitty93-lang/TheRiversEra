"""Exact one-way message cardinality versus Pauli fidelity."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bellflag import LABELS, q, solve as validate

def solve(spec):
    A,B=spec["left"],spec["right"]
    if not 1<=len(A)<=3 or len(B)!=2:
        raise ValueError("one to three sender flags and exactly two receiver flags")
    for channel in (A,B): validate(channel)
    left=sorted(A); right=sorted(B)
    def joint(a,b,k):
        return sum(q(A[a].get(p,0))*q(B[b].get(LABELS[i^k],0)) for i,p in enumerate(LABELS))
    rows={}
    for a in left:
        rows[a]=[max((joint(a,right[0],u)+joint(a,right[1],u^d),u) for u in range(4)) for d in range(4)]
    result=[]
    for cap in range(1,4):
        def score(ds):return sum(max(rows[a][d][0] for d in ds) for a in left)
        ds=max(combinations(range(4),cap),key=score)
        w=score(ds)
        assignments={}
        for a in left:
            d=max(ds,key=lambda x:rows[a][x][0]); u=rows[a][d][1]
            assignments[a]={"message":LABELS[d],"sender_correction":LABELS[u]}
        result.append({"messages_at_most":cap,"identity":str(w),"mean_fidelity":str((1+2*w)/3),
                       "sender":assignments,"receiver":{LABELS[d]:dict(zip(right,("I",LABELS[d]))) for d in ds}})
    return result

if __name__=="__main__":
    try:
        if len(sys.argv)!=2: raise ValueError("supply JSON path")
        with Path(sys.argv[1]).open("rb") as f: raw=f.read(65537)
        if len(raw)>65536: raise ValueError("input too large")
        print(json.dumps(solve(json.loads(raw)),indent=2,sort_keys=True))
    except (ValueError,KeyError,TypeError,OSError) as e:
        print(f"bellframebudget: {e}",file=sys.stderr)
        raise SystemExit(2)
