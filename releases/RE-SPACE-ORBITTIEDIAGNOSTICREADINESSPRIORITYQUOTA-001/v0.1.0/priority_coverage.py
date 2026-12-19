from fractions import Fraction as F
from cohort_triage import groups
def frontier(plan,price,weights):
    price=F(price); roster=tuple(sorted(groups(plan)));weights=dict(weights)
    if price<=0 or set(weights)!={(a,b) for a,b,n in roster} or any(type(w)!=int or w<0 for w in weights.values()):
        raise ValueError("positive price and exact nonnegative integer priorities required")
    states={(0,0):F(0)}
    for a,b,n in roster:
        c=price*a+b;w=weights[a,b]
        nexts={}
        for (size,score),paid in states.items():
            for k in range(n+1):
                key=size+k,score+k*w
                nexts[key]=min(nexts.get(key,paid+k*c),paid+k*c)
        states=nexts
    return tuple(sorted((cost,size,score) for (size,score),cost in states.items()))
def minimum_budget(points,min_cases,min_priority):
    if any(type(x)!=int or x<0 for x in (min_cases,min_priority)):raise ValueError("nonnegative integer targets required")
    return next((paid for paid,size,score in points if size>=min_cases and score>=min_priority),None)
def best_priority(points,budget,min_cases):
    budget=F(budget)
    if budget<0 or type(min_cases)!=int or min_cases<0:raise ValueError("valid budget and coverage floor required")
    return max((score for paid,size,score in points if size>=min_cases and paid<=budget),default=None)
