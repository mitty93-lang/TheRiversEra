"""Optimize flag-conditioned Pauli recovery on a declared rational joint law."""
from fractions import Fraction as F
from pathlib import Path
import json,re,sys
LABELS=("I","X","Z","Y")  # Pauli quotient I,X,Z,XZ by the global phase.
def q(x):
    if type(x) not in (str,int) or not re.fullmatch(r"[0-9]{1,8}(?:/[1-9][0-9]{0,7})?",str(x)):
        raise ValueError("expected bounded nonnegative rational")
    return F(x)

def solve(d):
    if not isinstance(d,dict) or not 1<=len(d)<=16:raise ValueError("provide 1-16 flag rows")
    rows={}
    for flag,row in d.items():
        if not flag or not isinstance(row,dict) or set(row)-set(LABELS):raise ValueError("invalid flag and Pauli row")
        rows[flag]=[q(row.get(k,0)) for k in LABELS]
    if sum(sum(r) for r in rows.values())!=1:raise ValueError("joint probabilities must total one")
    def argmax(r):return max(range(4),key=lambda i:r[i])
    def out(policy):
        weights=[F(0)]*4
        for k,r in rows.items():
            for i,v in enumerate(r):weights[i^policy[k]]+=v
        return {"corrections":{k:LABELS[i] for k,i in policy.items()},
                "residual_pauli":dict(zip(LABELS,map(str,weights))),
                "entanglement_fidelity":str(weights[0]),
                "mean_pure_state_fidelity":str((1+2*weights[0])/3),
                "worst_pure_state_fidelity_for_selected_policy":str(weights[0]+min(weights[1:]))}
    blind=argmax([sum(r[i] for r in rows.values()) for i in range(4)])
    return {"ignore_flag":out({k:blind for k in rows}),"use_flag":out({k:argmax(r) for k,r in rows.items()})}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError("supply JSON path")
        with Path(sys.argv[1]).open("rb") as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError("input too large")
        print(json.dumps(solve(json.loads(raw)),indent=2,sort_keys=True));return 0
    except (ValueError,KeyError,TypeError,OSError,RecursionError) as e:
        print(f"bellflag: {e}",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
