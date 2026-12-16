"""Compare jointly informed and separated Pauli frames on two synthetic independent links."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bellflag import LABELS,q,solve as validate

def solve(s):
    left=s["left"];right=s["right"]
    if not all(isinstance(x,dict) and 1<=len(x)<=2 for x in (left,right)):
        raise ValueError("one or two classical flags per link")
    validate(left);validate(right)
    la=sorted(left);lb=sorted(right)
    A={f:[q(left[f].get(k,0)) for k in LABELS] for f in la}
    B={f:[q(right[f].get(k,0)) for k in LABELS] for f in lb}
    c={(a,b):[sum(x*B[b][i^j] for i,x in enumerate(A[a])) for j in range(4)]
       for a,b in product(la,lb)}
    joint={ab:max(range(4),key=lambda j:c[ab][j]) for ab in c}
    def f(a,b):
        return sum(c[i,j][a[k]^b[l]] for k,i in enumerate(la) for l,j in enumerate(lb))
    solo_a=tuple(max(range(4),key=lambda j:A[i][j]) for i in la)
    solo_b=tuple(max(range(4),key=lambda j:B[i][j]) for i in lb)
    g,a,b=max((f(a,b),a,b) for a in product(range(4),repeat=len(la)) for b in product(range(4),repeat=len(lb)))
    jac=sum(c[ab][j] for ab,j in joint.items())
    def scores(v):return {"identity_probability":str(v),"mean_fidelity":str((1+2*v)/3)}
    return {"joint":dict(scores(jac),frames=[{"flags":[a,b],"correction":LABELS[j]} for (a,b),j in joint.items()]),
            "separate_optimum":dict(scores(g),left_frames=dict(zip(la,map(lambda j:LABELS[j],a))),
                                    right_frames=dict(zip(lb,map(lambda j:LABELS[j],b)))),
            "individual_greedy":scores(f(solo_a,solo_b))}
def main():
    try:
        if len(sys.argv)!=2:raise ValueError("supply JSON path")
        with Path(sys.argv[1]).open("rb") as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError("input too large")
        print(json.dumps(solve(json.loads(raw)),indent=2,sort_keys=True));return 0
    except (ValueError,KeyError,TypeError,OSError,RecursionError) as e:
        print(f"belljointframe: {e}",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
