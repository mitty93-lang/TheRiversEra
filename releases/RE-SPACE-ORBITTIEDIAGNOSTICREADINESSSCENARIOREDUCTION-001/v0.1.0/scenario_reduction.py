from cohort_triage import groups
from priority_scenarios import select
def reduce_losses(caps,scenarios):
    caps=dict(caps);keys=tuple(sorted(caps));scenarios=tuple(map(dict,scenarios))
    if not scenarios or any(not set(s)<=set(keys) for s in scenarios):raise ValueError("known scenario keys required")
    if any(type(n)!=int or n<0 for n in (*caps.values(),*(n for s in scenarios for n in s.values()))):
        raise ValueError("nonnegative integer loss and capacity required")
    rows=tuple(tuple(min(caps[k],s.get(k,0)) for k in keys) for s in scenarios)
    uniq=set(rows)
    keep=tuple(sorted(x for x in uniq if not any(x!=y and all(a<=b for a,b in zip(x,y)) for y in uniq)))
    cover=tuple(next(i for i,y in enumerate(keep) if all(a<=b for a,b in zip(x,y))) for x in rows)
    return tuple(dict(zip(keys,x)) for x in keep),cover
def solve(plan,price,weights,minimums,min_cases,min_priority,scenarios):
    reduced,cover=reduce_losses({(a,b):n for a,b,n in groups(plan)},scenarios)
    return select(plan,price,weights,minimums,min_cases,min_priority,reduced),reduced,cover
