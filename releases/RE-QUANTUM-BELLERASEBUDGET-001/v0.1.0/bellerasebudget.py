"""Deterministic Pauli recovery under a bounded mass of condition-dependent flag losses."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bellflag import LABELS,q,solve as validate

def solve(s):
    src=s["joint"]; e=q(s["loss_budget"])
    if not isinstance(src,dict) or not 1<=len(src)<=2 or not 0<=e<=1:
        raise ValueError("one or two flags, with loss budget in [0,1], required")
    validate(src)
    flags=sorted(src)
    rows=[[q(src[f].get(p,0)) for p in LABELS] for f in flags]
    def flag_payoff(x,k):return int(x in (0,k))
    def evaluate(policy):
        rob=[]; nom=[]; retained=[]; risks=[]
        for k in range(1,4):
            full=F(0); fallback=F(0); removable=F(0)
            for a,row in zip(policy,rows):
                for p,w in enumerate(row):
                    u,v=flag_payoff(a^p,k),flag_payoff(policy[-1]^p,k)
                    full+=w*u; fallback+=w*v
                    if u>v:removable+=w
            retained.append(full)
            rob.append(full-min(e,removable))
            risks.append(removable)
            nom.append((1-e)*full+e*fallback)
        return dict(correct={f:LABELS[a] for f,a in zip(flags,policy)},fallback=LABELS[policy[-1]],
                    independent_at_budget=str(min(nom)), robust_up_to_budget=str(min(rob)),
                    vulnerable_mass_by_axis=dict(zip(LABELS[1:],map(str,risks))),
                    no_loss_axis_fidelities=dict(zip(LABELS[1:],map(str,retained))))
    policies=[evaluate(p) for p in product(range(4),repeat=len(flags)+1)]
    return {"robust_policy":max(policies,key=lambda x:F(x["robust_up_to_budget"])),
            "independent_loss_policy":max(policies,key=lambda x:F(x["independent_at_budget"]))}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError("supply JSON path")
        with Path(sys.argv[1]).open("rb") as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError("input too large")
        print(json.dumps(solve(json.loads(raw)),indent=2,sort_keys=True));return 0
    except (ValueError,TypeError,KeyError,OSError,RecursionError) as e:
        print(f"bellerasebudget: {e}",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
