from fractions import Fraction as F
from cohort_triage import groups
def select(plan,price,weights,minimums,min_cases,min_priority):
    price=F(price);weights=dict(weights);minimums=dict(minimums)
    roster=tuple(sorted(groups(plan))); keys={(a,b) for a,b,n in roster}
    if price<=0 or set(weights)!=keys or not set(minimums)<=keys:
        raise ValueError("positive price and known script groups required")
    if any(type(x)!=int or x<0 for x in (*weights.values(),*minimums.values(),min_cases,min_priority)):
        raise ValueError("nonnegative integer priorities and quotas required")
    states={(0,0):(F(0),())}
    for a,b,n in roster:
        base=minimums.get((a,b),0)
        if base>n:return None
        nexts={};w=weights[a,b];cost=price*a+b
        for (count,score),(paid,alloc) in states.items():
            for t in range(base,n+1):
                key=min(min_cases,count+t),min(min_priority,score+t*w)
                new=(paid+t*cost,alloc+(t,))
                if key not in nexts or new<nexts[key]:nexts[key]=new
        states=nexts
    r=states.get((min_cases,min_priority))
    if r is None:return None
    paid,alloc=r
    return paid,tuple((a,b,t) for (a,b,n),t in zip(roster,alloc) if t)
