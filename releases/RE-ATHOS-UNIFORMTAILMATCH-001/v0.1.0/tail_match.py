"""Identify exact severity intervals when strict exceedance probability is known."""
from fractions import Fraction as F
from itertools import combinations
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from moment_blend import weights
from uniform_excess import solve as forward

def solve(profiles,mean,second_moment,threshold,observed_probability):
    if not 1<=len(profiles)<=12:raise ValueError("invalid profile count")
    g=[[(F(a),F(b)) for a,b in s] for s in profiles]
    if any(not 1<=len(s)<=6 or any(a>=b for a,b in s) for s in g):raise ValueError("invalid supports")
    m,q,t,target=map(F,(mean,second_moment,threshold,observed_probability))
    if not 0<=target<=1:raise ValueError("invalid probability")
    col=[]
    risk=[]
    for s in g:
        mu=sum((a+b)/2 for a,b in s);col.append((F(1),mu,mu*mu+sum((b-a)**2/12 for a,b in s)))
        z=forward(s,t);risk.append((F(z["probability_above"]),F(z["expected_excess"])))
    points=[]
    for k in range(1,min(3,len(g))+1):
        for ids in combinations(range(len(g)),k):
            z=weights([col[i] for i in ids],(F(1),m,q))
            if z is None or not all(w>0 for w in z):continue
            W=[F(0)]*len(g)
            for i,w in zip(ids,z):W[i]=w
            points.append((sum(w*risk[i][0] for i,w in zip(ids,z)),sum(w*risk[i][1] for i,w in zip(ids,z)),tuple(W)))
    if not points:return dict(feasible=False,reason="infeasible_moments")
    pmin=min(x[0] for x in points);pmax=max(x[0] for x in points)
    domain=[str(pmin),str(pmax)]
    if not pmin<=target<=pmax:return dict(feasible=False,reason="infeasible_probability",probability_domain=domain)
    candidates=[(e,w) for p,e,w in points if p==target]
    for (p,e,w),(v,f,u) in combinations(points,2):
        if min(p,v)<target<max(p,v):
            a=(target-v)/(p-v)
            candidates.append((a*e+(1-a)*f,tuple(a*x+(1-a)*y for x,y in zip(w,u))))
    def encode(z):
        e,w=z
        return dict(expected_excess=str(e),conditional_excess=str(e/target) if target else None,mixture=[dict(profile=i,weight=str(x)) for i,x in enumerate(w) if x])
    return dict(feasible=True,probability_domain=domain,observed_probability=str(target),minimum=encode(min(candidates)),maximum=encode(max(candidates)))

if __name__=="__main__":
    try:
        with open(sys.argv[1],"rb") as f:d=json.loads(f.read(32769))
        if set(d)!={"profiles","mean","second_moment","threshold","observed_probability"}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**d),sort_keys=True))
    except (ValueError,TypeError,IndexError,KeyError,OSError,ZeroDivisionError) as e:raise SystemExit(str(e))
