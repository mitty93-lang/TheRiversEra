from fractions import Fraction as F
from cohort_triage import groups
def select(plan,budget,price,weights):
    budget,price=F(budget),F(price)
    if budget<0 or price<=0:raise ValueError("valid budget and positive price required")
    weights=dict(weights)
    roster=tuple(sorted(groups(plan)))
    if set(weights)!={(a,b) for a,b,n in roster} or any(type(w)!=int or w<0 for w in weights.values()):
        raise ValueError("exact nonnegative integer weight for each script type required")
    best={0:(F(0),())}
    for a,b,n in roster:
        cost=price*a+b; w=weights[a,b]
        after={}
        for score,(paid,selected) in best.items():
            cap=min(n,(budget-paid)//cost) if cost else n
            for take in range(cap+1):
                s=score+take*w
                proposal=(paid+take*cost,selected+(take,))
                if s not in after or proposal<after[s]:after[s]=proposal
        best=after
    score=max(best)
    paid,alloc=best[score]
    return score,paid,tuple((a,b,t) for (a,b,n),t in zip(roster,alloc) if t)
def guaranteed(plan,budget,low,high,weights):
    low,high=F(low),F(high)
    if not 0<low<=high:raise ValueError("valid price interval required")
    return select(plan,budget,high,weights)
