"""Exact worst-state recovery within a mixture of at most two Pauli policies."""
from fractions import Fraction as F
from itertools import combinations,product
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bellflag import LABELS,q,solve as average

def solve(s):
    if not isinstance(s,dict) or not 1<=len(s)<=2:raise ValueError("provide one or two flag rows")
    avg=average(s); flags=sorted(s)
    laws=[[q(s[f].get(p,0)) for p in LABELS] for f in flags]
    policies=list(product(range(4),repeat=len(flags)))
    def values(p):
        w=[F(0)]*4
        for j,r in zip(p,laws):
            for a,v in enumerate(r):w[a^j]+=v
        return w
    dist={p:values(p) for p in policies}
    axes={p:[r[0]+a for a in r[1:]] for p,r in dist.items()}
    pure=max(policies,key=lambda p:min(axes[p]))
    maxrecord=(min(axes[pure]),pure,pure,F(0))
    for p,q_ in combinations(policies,2):
        a,b=axes[p],axes[q_]
        delta=[y-x for x,y in zip(a,b)]
        for i,j in combinations(range(3),2):
            den=delta[i]-delta[j]
            if not den:continue
            t=(a[j]-a[i])/den
            if not 0<t<1:continue
            z=min(x+t*y for x,y in zip(a,delta))
            if z>maxrecord[0]:maxrecord=(z,p,q_,t)
    z,p,r,t=maxrecord
    def names(y):return {f:LABELS[i] for f,i in zip(flags,y)}
    identity=(1-t)*dist[p][0]+t*dist[r][0]
    return {"mean_optimal_reference":avg["use_flag"],"best_deterministic_worst":str(min(axes[pure])),
            "optimized_two_policy":{"worst":str(z),"mean":str((1+2*identity)/3),
                                    "policy_a":names(p),"policy_b":names(r),"weight_b":str(t)}}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError("supply JSON path")
        with Path(sys.argv[1]).open("rb") as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError("input too large")
        print(json.dumps(solve(json.loads(raw)),indent=2,sort_keys=True));return 0
    except (ValueError,KeyError,TypeError,OSError,RecursionError) as e:
        print(f"bellmix: {e}",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
