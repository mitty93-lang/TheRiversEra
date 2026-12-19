from fractions import Fraction as F
from cohort_triage import groups
def select(plan,price,weights,minimums,min_cases,min_priority,scenarios):
    price=F(price);weights=dict(weights);minimums=dict(minimums)
    roster=tuple(sorted(groups(plan)));keys={(a,b) for a,b,n in roster}
    scenarios=tuple(dict(s) for s in scenarios)
    if price<=0 or set(weights)!=keys or not set(minimums)<=keys or not scenarios or any(not set(s)<=keys for s in scenarios):
        raise ValueError("positive price, exact known script groups and at least one loss scenario required")
    counts=(*weights.values(),*minimums.values(),min_cases,min_priority,*(v for s in scenarios for v in s.values()))
    if any(type(v)!=int or v<0 for v in counts):raise ValueError("nonnegative integer counts required")
    states={((0,0),)*len(scenarios):(F(0),())}
    for a,b,available in roster:
        g=(a,b);w=weights[g];quota=minimums.get(g,0);cost=price*a+b
        losses=tuple(s.get(g,0) for s in scenarios)
        lower=quota+max(losses) if quota else 0
        after={}
        for z,(paid,chosen) in states.items():
            for t in range(lower,available+1):
                kept=[max(0,t-l) for l in losses]
                state=tuple((min(min_cases,c+n),min(min_priority,v+w*n)) for (c,v),n in zip(z,kept))
                record=(paid+t*cost,chosen+((a,b,t),))
                if state not in after or record<after[state]:after[state]=record
        states=after
    best=states.get(((min_cases,min_priority),)*len(scenarios))
    if best is None:return None
    return best[0],tuple(x for x in best[1] if x[2])
