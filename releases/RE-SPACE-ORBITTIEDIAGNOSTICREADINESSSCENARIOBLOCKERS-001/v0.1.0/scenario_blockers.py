from fractions import Fraction as F
from itertools import product,combinations
from cohort_triage import groups
from priority_scenarios import select
def core_with_blockers(plan,profiles,scenarios):
    profiles=tuple(profiles);scenarios=tuple(map(dict,scenarios))
    if not profiles or not scenarios:raise ValueError("nonempty profiles and scenarios required")
    roster=tuple(sorted(groups(plan)));keys=[(a,b) for a,b,n in roster]
    evidence=set(); full=[]
    for price,weights,quotas,count,score in profiles:
        price=F(price);weights=dict(weights);quotas=dict(quotas)
        answer=select(plan,price,weights,quotas,count,score,scenarios);full.append(answer)
        ceiling=None if answer is None else answer[0]
        def meets(t,loss):
            remain=tuple(max(0,v-loss.get(k,0)) for k,v in zip(keys,t))
            return sum(remain)>=count and sum(weights[k]*v for k,v in zip(keys,remain))>=score and all(v>=quotas.get(k,0) for k,v in zip(keys,remain))
        for counts in product(*(range(n+1) for a,b,n in roster)):
            cost=sum((price*a+b)*v for (a,b,n),v in zip(roster,counts))
            if (ceiling is not None and cost>=ceiling) or not meets(counts,{}):continue
            blocked=frozenset(i for i,s in enumerate(scenarios) if not meets(counts,s))
            if not blocked:raise RuntimeError("inconsistent full optimum")
            evidence.add(blocked)
    blocks=tuple(sorted((s for s in evidence if not any(t<s for t in evidence)),key=lambda x:(len(x),tuple(sorted(x)))))
    ids=range(len(scenarios))
    for n in range(len(scenarios)+1):
        for picked in combinations(ids,n):
            if all(b.intersection(picked) for b in blocks):
                return tuple(full),picked,tuple(tuple(sorted(b)) for b in blocks)
    raise RuntimeError("no covering scenario subset")
