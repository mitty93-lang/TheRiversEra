"""Exact minimax hidden Pauli-frame randomization on a common binary subgroup."""
from fractions import Fraction as F
import json,sys

def solve(a,b):
    a,b=F(a),F(b)
    if not 0<=a<=1 or not 0<=b<=1:raise ValueError("marginal outside unit interval")
    l,h=abs(a+b-1),1-abs(a-b)
    if l>=F(1,2):r=F(1)
    elif h<=F(1,2):r=F(0)
    else:r=F(1,2)
    def quality(z):return (1-r)+(2*r-1)*z
    w=min(quality(l),quality(h)); d=max(l,1-h)
    return dict(identity_coupling_interval=[str(l),str(h)],choose_identity_probability=str(r),
                randomized_worst_identity=str(w),deterministic_worst_identity=str(d),
                randomized_worst_average_fidelity=str((1+2*w)/3))
if __name__=="__main__":
    try:
        with open(sys.argv[1],encoding="utf-8") as f:d=json.loads(f.read(4097))
        if set(d)!={"left_identity","right_identity"}:raise ValueError("invalid fields")
        if any(type(v) not in (str,int) for v in d.values()):raise ValueError("use decimal or rational strings")
        print(json.dumps(solve(d["left_identity"],d["right_identity"]),indent=2,sort_keys=True))
    except (ValueError,TypeError,OSError,IndexError,ZeroDivisionError) as e:raise SystemExit(str(e))
